"""Script markers resolved to seconds from the real performance, so graphics follow words, not clock time.

    scripts/taketwo run moments <script.json> <words.json> --segment hook [--words-out captions.json]
    scripts/taketwo run moments <script.txt> <words.json> [--edl edl.json --out edl.resolved.json] [--words-out words.marked.json]

Authoritative projections accept explicit spoken/display pairs. Exact ASR alternatives collapse to one
caption with the real aggregate word extent. Canonical ASR display spellings qualify only when
mechanically equivalent to the spoken form (numbers, joined brands, spaced acronyms). Arbitrary
phonetic respellings require the spoken form or listening review. Authored pronunciation never
grants listening review. Paired captions carry script_unit provenance so a later listening note
can be reused only for the same source, segment, occurrence, display and spoken pair.

Script grammar (a subset of Hypit's, same spellings):
    @{name!}   a moment at the start of the next word        @{~name!}  a moment at the end of the previous word
    @{name}    open a selection at the next word's start     @{~name}   open at the previous word's end
    @{/name}   close at the previous word's end              @{/name~}  close at the next word's start
    ||         a caption cue break (the next word gets break_before: true in --words-out)
Markers and || contribute no words. Everything else is the spoken script, matched to the take's words with
transcribe.fix_words, so every script word inherits a heard timing even when the ASR misspelled it.

Prints {"moments": {name: t}, "selections": {name: [t0, t1]}, "words": [...]} . With --edl, every string time in the
EDL is replaced: "@name" (a moment, or a selection's start), "@name.start", "@name.end", "@name+0.4", "@name.end-0.2".
A name the script does not define is refused, never guessed. A marker that lands on a word the recognizer did not return (an
`inferred` word from transcribe.fix_words: a borrowed slot, not a heard timing) is refused too, unless the word carries a
`reviewed` note from someone who listened; the fact goes in a graphic, the words stay listed under unresolved (2026-09-25).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import TaketwoError  # noqa: E402
from transcribe import fix_words  # noqa: E402

MARK = re.compile(r"@\{(~?)(/?)([a-z][a-z0-9_-]*)(!?)(~?)\}")


def parse(script: str) -> tuple[list[str], list[dict], list[int]]:
    """Return (spoken tokens, markers with their token index, indexes of tokens that start a new cue)."""
    tokens: list[str] = []; markers: list[dict] = []; breaks: list[int] = []
    pos = 0
    for piece in re.split(r"(@\{[^}]*\}|\|\|)", script):
        if not piece:
            continue
        m = MARK.fullmatch(piece)
        if m:
            tilde_before, close, name, bang, tilde_after = m.groups()
            markers.append({"name": name, "kind": "moment" if bang else ("close" if close else "open"),
                            "left": bool(tilde_before) or bool(close and not tilde_after), "index": len(tokens)})
            if close and tilde_after:
                markers[-1]["left"] = False
            continue
        if piece == "||":
            breaks.append(len(tokens)); continue
        if piece.startswith("@{"):
            raise TaketwoError(f"bad marker {piece!r}; the grammar is @{{name!}}, @{{~name!}}, @{{name}}, @{{~name}}, @{{/name}}, @{{/name~}}")
        tokens += piece.split()
    return tokens, markers, breaks


def _projected_timing(projection: dict, words: list[dict]):
    """Collapse only exact authored alternatives, then retain fix_words' correction evidence."""
    from script import project
    from transcribe import norm_tokens
    if not isinstance(projection.get("source"), str) or not isinstance(projection.get("segment"), str):
        raise TaketwoError("moments needs a projection returned by script.project")
    current = project(projection["source"], projection["segment"])
    if {k: v for k, v in projection.items() if k != "revision"} != {k: v for k, v in current.items() if k != "revision"}:
        raise TaketwoError("stale or altered script projection; project the source segment again")
    units = projection["units"]
    heard = [dict(w) for w in words if w.get("type", "word") == "word"]
    if not heard:
        raise TaketwoError("cannot align a script without heard words")
    def lexical(text):
        # Keep every spoken word, including articles and currency words. Normal
        # recognizer punctuation/case drift is harmless; absent words are not.
        return re.findall(r"[^\W_]+(?:[.'’][^\W_]+)*|[$%]", text.lower())
    def canonical(text):
        # Protect currency and percent units from norm_tokens' dollar stripping.
        text = text.lower()
        currency = len(re.findall(r"\bdollars?\b|\$", text))
        text = re.sub(r"\bdollars?\b|\$", " ", text)
        return norm_tokens(text.replace("%", " percent ")) + ["currencydollars"] * currency
    def equivalent(a, b):
        a, b = lexical(a), lexical(b)
        return bool(a) and a == b
    def display_equivalent(unit):
        a, b = canonical(unit["spoken"]), canonical(unit["display"])
        if a == b and a:
            return True
        return bool(a and b) and all(t.isalpha() for t in a + b) and "".join(a) == "".join(b)
    # A small edit-distance lattice preserves occurrence order. Only exact spoken or
    # canonical display spans earn a collapse; substitutions remain normal fix evidence.
    n, m = len(units), len(heard)
    def provenance(index):
        unit = units[index]
        return {"source": projection["source"], "segment": projection["segment"], "index": index,
                "display": unit["display"], "spoken": unit["spoken"]}
    scores = {(0, 0): (0, 0)}; previous = {}
    def offer(i, j, ni, nj, cost, matched=False):
        old = scores[(i, j)]
        score = (old[0] + cost, old[1] - int(matched))
        if (ni, nj) not in scores or score < scores[(ni, nj)]:
            scores[(ni, nj)] = score
            previous[(ni, nj)] = ((i, j), matched)
    for i in range(n + 1):
        for j in range(m + 1):
            if (i, j) not in scores:
                continue
            if i < n:
                offer(i, j, i + 1, j, 1)
            if j < m:
                offer(i, j, i, j + 1, 1)
            if i < n and j < m:
                offer(i, j, i + 1, j + 1, 1)
                unit = units[i]
                forms = [unit["spoken"]]
                if display_equivalent(unit):
                    forms.append(unit["display"])
                longest = max(len(f.split()) for f in forms)
                for end in range(j + 1, min(m, j + longest) + 1):
                    text = " ".join(w["text"] for w in heard[j:end])
                    reviewed_pair = (unit["paired"] and end == j + 1 and heard[j].get("inferred")
                                     and heard[j].get("reviewed") and heard[j].get("script_unit") == provenance(i)
                                     and equivalent(text, unit["display"]))
                    if reviewed_pair or any(equivalent(text, f) for f in forms):
                        offer(i, j, i + 1, end, 0, True)
    matches = {}; cursor = (n, m)
    while cursor != (0, 0):
        prior, matched = previous[cursor]
        if matched:
            matches[prior[1]] = (cursor[1], prior[0])
        cursor = prior
    # Alphabetic sentinels cannot accidentally normalize as number strings.
    def label(i):
        letters = ""
        while True:
            letters = chr(97 + i % 26) + letters
            i = i // 26 - 1
            if i < 0:
                break
        value = "scriptprojectionunit" + letters
        while any(value in w["text"].lower() for w in heard):
            value += "x"
        return value
    labels = [label(i) for i in range(n)]
    collapsed = []; roots = {}; j = 0
    while j < m:
        if j not in matches:
            collapsed.append(heard[j]); j += 1; continue
        end, index = matches[j]
        span = heard[j:end]
        roots[labels[index]] = " ".join(s.get("heard", "") if s.get("inferred") else s["text"] for s in span).strip()
        w = dict(span[0]); w.update(text=labels[index], start=min(s["start"] for s in span), end=max(s["end"] for s in span))
        flagged = [s for s in span if s.get("inferred") or s.get("dropped")]
        if flagged:
            w["inferred"] = True
            w["heard"] = " ".join(s.get("heard", "") if s.get("inferred") else s["text"] for s in span).strip()
            notes = list(dict.fromkeys(s.get("reviewed") for s in flagged if s.get("reviewed")))
            w.pop("reviewed", None)
            if all(s.get("reviewed") for s in flagged):
                w["reviewed"] = "; ".join(notes)
            for field in ("dropped", "dropped_windows"):
                values = [value for s in span for value in s.get(field, [])]
                if values:
                    w[field] = values
        collapsed.append(w); j = end
    timed = fix_words(collapsed, " ".join(labels))
    if len(timed) != n:
        raise TaketwoError("projection alignment did not produce every caption unit")
    for index, (unit, w) in enumerate(zip(units, timed)):
        w["text"] = unit["display"]
        w.pop("script_unit", None)
        if unit["paired"]:
            w["script_unit"] = provenance(index)
        if w.get("heard"):
            for label_, original in zip(labels, units):
                w["heard"] = re.sub(r"\b" + label_ + r"\b", roots.get(label_, original["spoken"]), w["heard"])
    _, markers, breaks = parse(projection["marked_speech"])
    boundaries = {u["spoken_start"]: i for i, u in enumerate(units)}
    boundaries[units[-1]["spoken_end"]] = n
    for marker in markers:
        marker["index"] = boundaries[marker["index"]]
    return [u["display"] for u in units], markers, [boundaries[b] for b in breaks], timed


def resolve(script: str | dict, words: list[dict]) -> dict:
    if isinstance(script, dict):
        tokens, markers, breaks, timed = _projected_timing(script, words)
    else:
        tokens, markers, breaks = parse(script)
        if not tokens:
            raise TaketwoError("the script has no spoken words")
        timed = fix_words(words, " ".join(tokens))
    if len(timed) != len(tokens):
        raise TaketwoError(f"alignment gave {len(timed)} timed words for {len(tokens)} script words; check the transcript")
    n = len(timed)
    unresolved = [w["text"] for w in timed if w.get("inferred") and not w.get("reviewed")]
    def at(idx: int, left: bool) -> float:
        w = timed[idx - 1] if left and idx > 0 else timed[min(idx, n - 1)]
        if w.get("inferred") and not w.get("reviewed"):
            raise TaketwoError(f"marker lands on {w['text']!r}, a script word the recognizer did not return (it heard {w.get('heard', '') or 'nothing'!r} there; "
                               f"the time is borrowed). Bind the marker to a heard word, carry the fact with a graphic, or listen and record the "
                               f"correction with transcribe.py fix --reviewed. Unresolved: {' '.join(unresolved)}")
        if left:
            return round(timed[idx - 1]["end"], 3) if idx > 0 else round(timed[0]["start"], 3)
        return round(timed[idx]["start"], 3) if idx < n else round(timed[-1]["end"], 3)
    moments: dict[str, float] = {}; opens: dict[str, float] = {}; selections: dict[str, list[float]] = {}
    for mk in markers:
        name = mk["name"]
        if mk["kind"] == "moment":
            if name in moments:
                raise TaketwoError(f"moment {name} defined twice")
            moments[name] = at(mk["index"], mk["left"])
        elif mk["kind"] == "open":
            if name in opens or name in selections:
                raise TaketwoError(f"selection {name} opened twice")
            opens[name] = at(mk["index"], mk["left"])
        else:
            if name not in opens:
                raise TaketwoError(f"selection {name} closed before it was opened")
            selections[name] = [opens.pop(name), at(mk["index"], mk["left"])]
    if opens:
        raise TaketwoError(f"selections never closed: {sorted(opens)}")
    clash = set(moments) & set(selections)
    if clash:
        raise TaketwoError(f"names used as both moment and selection: {sorted(clash)}")
    for i in breaks:
        if i < n:
            timed[i]["break_before"] = True
    return {"moments": moments, "selections": selections, "words": timed, "unresolved": unresolved}


REF = re.compile(r"^@([a-z][a-z0-9_-]*)(?:\.(start|end))?(?:\s*([+-])\s*([0-9.]+))?$")


def resolve_edl(edl, res: dict):
    """Replace every "@name..." string in the EDL with seconds. Lists and dicts are walked; other values pass through."""
    if isinstance(edl, dict):
        return {k: resolve_edl(v, res) for k, v in edl.items()}
    if isinstance(edl, list):
        return [resolve_edl(v, res) for v in edl]
    if isinstance(edl, str) and edl.startswith("@"):
        m = REF.match(edl.strip())
        if not m:
            raise TaketwoError(f"bad time reference {edl!r}; use @name, @name.start, @name.end, @name+0.4")
        name, side, sign, off = m.groups()
        if name in res["moments"]:
            if side:
                raise TaketwoError(f"{name} is a moment; it has no .{side}")
            t = res["moments"][name]
        elif name in res["selections"]:
            t = res["selections"][name][1 if side == "end" else 0]
        else:
            raise TaketwoError(f"{edl!r}: the script defines no marker named {name}")
        if sign:
            t += float(off) * (1 if sign == "+" else -1)
        return round(t, 3)
    return edl


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script"); ap.add_argument("words"); ap.add_argument("--edl"); ap.add_argument("--out"); ap.add_argument("--words-out")
    ap.add_argument("--segment", help="project this named segment from an authoritative script JSON")
    a = ap.parse_args()
    try:
        w = json.load(open(a.words)); words = w["words"] if isinstance(w, dict) else w
        if a.segment:
            from script import project
            source = project(a.script, a.segment)
        else:
            source = Path(a.script).read_text()
        res = resolve(source, words)
        if a.words_out:
            Path(a.words_out).write_text(json.dumps({"words": res["words"]}, indent=1))
        if a.edl:
            out = resolve_edl(json.load(open(a.edl)), res)
            if not a.out:
                raise TaketwoError("--edl needs --out")
            Path(a.out).write_text(json.dumps(out, indent=1))
        if res["unresolved"]:
            print(f"warning: {len(res['unresolved'])} script word(s) the recognizer did not return, kept with borrowed times and inferred: true, not reviewed: {' '.join(res['unresolved'])}", file=sys.stderr)
        print(json.dumps({"moments": res["moments"], "selections": res["selections"], "words": len(res["words"]), "unresolved": res["unresolved"]}, indent=1))
    except TaketwoError as e:
        print(f"refused: {e}", file=sys.stderr); sys.exit(2)


if __name__ == "__main__":
    main()
