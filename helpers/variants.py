"""Variants from one finished edit, cheaply: new hooks (the only paid part, one clip each), caption styles, supers,
edit presets. Everything but the hook clip is a re-compose, which costs nothing.

    scripts/taketwo run variants <edl.json> --out out/ [--hooks hooks.json] [--captions pill-karaoke,box,stroke]
                               [--supers supers.json] [--presets clean,punchy] [--max 12]

hooks.json:  [{"name": "money", "src": "clips/hook_money.mp4", "words": "clips/hook_money.words.json"}, ...]
             each replaces [0, replace_until] on the output timeline; omit replace_until to replace the first segment.
             Optional in/out/speed select the new clip range. Its words use the SOURCE clip's timeline.
             No words file means an uncaptioned opening. Cues inside the old opening are removed, body cues shift.
             Crossing cues must declare scope: hook (remove), body (keep tail), global (continuous).
             A three-second edit may need a longer paid clip because of provider minimums.
supers.json: [{"name": "owe", "lines": ["COMPANIES OWE YOU", "CLAIM UP TO $19,500"], "style": "red-card", "until": 5.4}, ...]
             each replaces the overlays of kind "super" that start before 3 s.
presets:     clean (as given) | punchy (14% punch-ins on stressed words, a white flash on each cut; the stressed words are
             measure.py's loudest words when --measure <measure.json of the output> is given, otherwise no automatic emphasis) | calm (no punch-ins, no flashes, no stickers).

Writes out/<hook>-<caption>-<super>-<preset>.mp4 for every combination (capped by --max) and out/manifest.json. Each run also keeps an immutable manifest-<id>.json and unique EDL/word files.
"""
from __future__ import annotations

import argparse
import copy
import itertools
import json
import math
import re
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import TaketwoError, ffprobe  # noqa: E402
from compose import compose, seg_duration  # noqa: E402


def with_hook(edl: dict, base: Path, hook: dict, tmp_words: Path) -> dict:
    """Replace an explicit opening window; keep the remaining picture and timeline.

    `replace_until` is on the old OUTPUT timeline (defaults to first segment length).
    Hook in/out/speed select the new take; its words are on the source timeline.
    Cues wholly inside the old opening are removed. Cues after it shift together.
    A cue crossing the seam needs scope=hook (remove), body (keep its tail), or
    global (keep across both). This is ownership, not a creative classification.
    No generation happens here. The caller supplies new media and can add its cues.
    """
    e = copy.deepcopy(edl)
    if not e.get("segments"):
        raise TaketwoError("hook replacement needs a picture spine")
    boundary = float(hook.get("replace_until", seg_duration(e["segments"][0], base)))
    if not math.isfinite(boundary) or boundary <= 0:
        raise TaketwoError("replace_until must be a finite positive time")
    allowed = {"src", "in", "out", "speed", "audio", "fit", "grade", "gain_db", "bed_gain_db", "punch", "blur"}
    new = {k: copy.deepcopy(v) for k, v in hook.items() if k in allowed}
    new.setdefault("in", 0); new.setdefault("speed", 1.0)
    new_len = seg_duration(new, base)
    shift = new_len - boundary
    cursor = 0.0; retained = []
    for i, segment in enumerate(e["segments"]):
        duration = seg_duration(segment, base)
        transition = float((segment.get("transition") or {}).get("seconds", 0)) if i else 0
        start = cursor - transition; end = start + duration
        if transition and start < boundary < start + transition:
            raise TaketwoError("hook boundary crosses a transition; choose a clean seam or author a variant EDL")
        if end > boundary + 1e-8:
            part = copy.deepcopy(segment)
            removed = max(0.0, boundary - start)
            if removed:
                part["in"] = float(part.get("in", 0)) + removed * float(part.get("speed", 1))
                part.pop("transition", None)
                part["punch"] = [{**p, "at": p["at"] - removed} for p in part.get("punch", []) if p["at"] >= removed]
                part["blur"] = [[max(0, a - removed), b - removed] for a, b in part.get("blur", []) if b > removed]
            retained.append(part)
        cursor = end
    if boundary >= cursor - 1e-8:
        raise TaketwoError("replace_until must leave a shared body after the opening")
    # A transition exactly at the seam would blend the new take with body frames
    # the original intro overlapped. Make that edit explicitly instead of guessing.
    if retained and retained[0].get("transition"):
        raise TaketwoError("first body segment has an incoming transition; author a clean hook seam")
    e["segments"] = [new, *retained]

    def move_cue(cue, collection):
        c = copy.deepcopy(cue)
        at = float(c.get("at", 0)); until = c.get("until")
        if until is None and collection in ("voice", "sfx"):
            source_end = float(c["out"]) if c.get("out") is not None else ffprobe(base / c["src"])["duration"]
            until = at + (source_end - float(c.get("in", 0))) / float(c.get("speed", 1))
        scope = c.get("scope")
        if scope not in (None, "hook", "body", "global"):
            raise TaketwoError(f"unknown cue scope {scope!r}")
        if scope == "hook":
            return None
        if at >= boundary - 1e-8:
            c["at"] = round(at + shift, 6)
            if c.get("until") is not None:
                c["until"] = round(float(c["until"]) + shift, 6)
            return c
        if scope == "global":
            # Continuous global audio keeps its source clock; static drawn cues
            # retain their start and extend their end with the changed ad length.
            if c.get("until") is not None and float(c["until"]) >= boundary:
                c["until"] = round(float(c["until"]) + shift, 6)
            return c
        if until is None or float(until) <= boundary + 1e-8:
            return None
        if scope != "body":
            raise TaketwoError(f"{collection} cue at {at:g} crosses hook boundary {boundary:g}; set scope to hook, body or global")
        if collection in ("layers", "voice", "sfx"):
            c["in"] = float(c.get("in", 0)) + (boundary - at) * float(c.get("speed", 1))
        if collection == "sfx":
            c["trim_silence"] = False
        c["at"] = round(new_len, 6)
        if c.get("until") is not None:
            c["until"] = round(float(c["until"]) + shift, 6)
        return c

    for collection in ("layers", "images", "overlays"):
        e[collection] = [m for c in e.get(collection, []) if (m := move_cue(c, collection)) is not None]
    au = e.get("audio") or {}
    for collection in ("voice", "sfx"):
        if collection in au:
            au[collection] = [m for c in au[collection] if (m := move_cue(c, collection)) is not None]
    cap = e.get("captions") or {}
    if cap.get("words"):
        j = json.loads((base / cap["words"]).read_text()); ws = j["words"] if isinstance(j, dict) else j
        if any(w["start"] < boundary - 1e-6 and w["end"] > boundary + 1e-6 for w in ws if w.get("type", "word") == "word"):
            raise TaketwoError("hook boundary cuts through a captioned word; choose a speech boundary")
        kept = [{**w, "start": round(w["start"] + shift, 6), "end": round(w["end"] + shift, 6)} for w in ws if w["start"] >= boundary - 1e-6]
        hw = []
        if hook.get("words"):
            hj = json.loads((base / hook["words"]).read_text()); source_words = hj["words"] if isinstance(hj, dict) else hj
            first = float(new["in"]); speed = float(new["speed"]); last = first + new_len * speed
            for w in source_words:
                if w["end"] <= first or w["start"] >= last:
                    continue
                if w["start"] < first - 1e-6 or w["end"] > last + 1e-6:
                    raise TaketwoError("new hook trim cuts through a word")
                hw.append({**w, "start": round((w["start"] - first) / speed, 6), "end": round((w["end"] - first) / speed, 6)})
        tmp_words.parent.mkdir(parents=True, exist_ok=True)
        tmp_words.write_text(json.dumps({"words": sorted(hw + kept, key=lambda w: w["start"])}, indent=2))
        cap["words"] = str(tmp_words.resolve())
    if cap.get("exclude"):
        cap["exclude"] = [[round(max(a, boundary) + shift, 6), round(b + shift, 6)] for a, b in cap["exclude"] if b > boundary]
    if e.get("endcard"):
        if e["endcard"]["start"] < boundary:
            raise TaketwoError("end card begins inside the replaced opening")
        e["endcard"]["start"] = round(e["endcard"]["start"] + shift, 6)
    if e.get("watermark", {}).get("dark_from") is not None:
        old = e["watermark"]["dark_from"]
        e["watermark"]["dark_from"] = round(old + shift, 6) if old >= boundary else old
    if e.get("duration") is not None:
        e["duration"] = round(e["duration"] + shift, 6)
    return e


def with_super(edl: dict, sup: dict) -> dict:
    e = copy.deepcopy(edl); e["overlays"] = [o for o in e.get("overlays") or [] if not (o.get("kind") == "super" and float(o.get("at", 0)) < 3)]
    e["overlays"].insert(0, {"kind": "super", "lines": sup["lines"], "style": sup.get("style", "red-card"), "at": 0, "until": float(sup.get("until", 5.0)), "position": sup.get("position", "safe-top")})
    return e


def with_preset(edl: dict, base: Path, name: str, stressed: list | None = None) -> dict:
    e = copy.deepcopy(edl)
    if name == "clean":
        return e
    if name == "calm":
        for s in e["segments"]:
            s.pop("punch", None)
        e["overlays"] = [o for o in e.get("overlays") or [] if o.get("kind") not in ("flash", "sticker")]
        return e
    if name == "punchy":
        cap = e.get("captions") or {}; words = []
        if cap.get("words") and (base / cap["words"]).exists():
            j = json.load(open(base / cap["words"])); words = j["words"] if isinstance(j, dict) else j
        t = 0.0; ovs = e.setdefault("overlays", [])
        for i, s in enumerate(e["segments"]):
            d = seg_duration(s, base)
            if i > 0 and not any(o.get("kind") == "flash" and abs(o["at"] - t) < 0.1 for o in ovs):
                ovs.append({"kind": "flash", "at": round(t, 3)})
            inside = [w for w in words if t + 0.4 <= w["start"] <= t + d - 0.6 and w.get("type", "word") == "word"]
            if stressed:  # measured loudest words (measure.py stressedWords, output timeline) when given
                stress = [w for w in inside if any(abs(x["at"] - w["start"]) < 0.15 for x in stressed)]
            else:  # do not infer meaning or emphasis from word length
                stress = []
            s["punch"] = list(s.get("punch") or []) + [{"at": round(w["start"] - t, 3), "scale": 1.14, "width": 0.9} for w in stress]
            t += d
        return e
    raise TaketwoError(f"unknown edit preset: {name}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edl"); ap.add_argument("--out", required=True); ap.add_argument("--hooks"); ap.add_argument("--captions", default=""); ap.add_argument("--supers"); ap.add_argument("--presets", default="clean"); ap.add_argument("--max", type=int, default=12); ap.add_argument("--preview", action="store_true"); ap.add_argument("--measure", help="measure.json of the base render, for measured stress words")
    a = ap.parse_args()
    edl_path = Path(a.edl).resolve(); base = edl_path.parent; edl = json.load(open(edl_path)); out_dir = Path(a.out); out_dir.mkdir(parents=True, exist_ok=True)
    hooks = [{"name": "base"}] + (json.load(open(a.hooks)) if a.hooks else [])
    caps = [c for c in a.captions.split(",") if c] or [(edl.get("captions") or {}).get("style", "box")]
    supers = [{"name": "base"}] + (json.load(open(a.supers)) if a.supers else [])
    presets = [p for p in a.presets.split(",") if p] or ["clean"]
    stressed = (json.load(open(a.measure)).get("audio") or {}).get("stressedWords") if a.measure else None
    if a.max <= 0:
        ap.error("--max must be positive")
    combinations = list(itertools.islice(itertools.product(hooks, caps, supers, presets), a.max))
    names = []
    for h, c, s, p in combinations:
        name = "-".join(x for x in (h["name"], c, s["name"], p) if x)
        if not re.fullmatch(r"[a-zA-Z0-9_.-]+", name):
            ap.error("variant names must contain only letters, numbers, underscores, dots or hyphens")
        names.append(name)
    if len(names) != len(set(names)):
        ap.error("variant names collide; give hooks and supers distinct names")
    run_id = uuid.uuid4().hex[:12]
    manifest = []
    for name, (h, c, s, p) in zip(names, combinations):
        try:
            e = copy.deepcopy(edl); variant_stress = stressed
            if h.get("src"):
                old = float(h.get("replace_until", seg_duration(edl["segments"][0], base)))
                e = with_hook(e, base, h, base / f"words_{name}_{run_id}.json")
                delta = seg_duration(e["segments"][0], base) - old
                if stressed:
                    variant_stress = [{**x, "at": x["at"] + delta} for x in stressed if x["at"] >= old]
            if s.get("lines"):
                e = with_super(e, s)
            e = with_preset(e, base, p, variant_stress)
            if e.get("captions") is not None:
                e.setdefault("captions", {})["style"] = c
                if e["captions"].get("words"):
                    original_words = base / e["captions"]["words"]
                    frozen_words = base / f"captions_{name}_{run_id}.json"
                    frozen_words.write_bytes(original_words.read_bytes())
                    e["captions"]["words"] = str(frozen_words)
            vp = base / f"edl_variant_{name}_{run_id}.json"; vp.write_text(json.dumps(e, indent=2))
            r = compose(vp, out_dir / f"{name}.mp4", a.preview)
            manifest.append({"name": name, "hook": h["name"], "captions": c, "super": s["name"], "preset": p, "edl": str(vp), **r})
        except Exception as ex:
            manifest.append({"name": name, "error": str(ex)[:1000]})
    content = json.dumps(manifest, indent=2)
    (out_dir / f"manifest-{run_id}.json").write_text(content)
    (out_dir / "manifest.json").write_text(content); print(content)
    if any("error" in item for item in manifest):
        sys.exit(1)



if __name__ == "__main__":
    main()
