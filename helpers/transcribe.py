"""Word-level transcription, packing and script comparison.

    scripts/taketwo run transcribe <media> [--out words.json] [--engine scribe|whisper] [--language en] [--speakers N]
    scripts/taketwo run transcribe pack <words.json> [--gap 0.5]          # phrase lines "[start-end] Sx text" for reading
    scripts/taketwo run transcribe dossier manifest.json --out folder   # cached cross-take evidence, no ASR calls
    scripts/taketwo run transcribe compare <words.json> "<the script>"    # transcript differences; pronunciation stays unverified
    scripts/taketwo run transcribe shift <words.json> <seconds> [--out]   # move every timing (place a clip on the edit timeline)
    scripts/taketwo run transcribe merge <out.json> <words1.json>@<at1> <words2.json>@<at2> ...  # one timeline for captions
    scripts/taketwo run transcribe batch <dir> [--workers 4]              # every clip in a directory, cached, in parallel
    scripts/taketwo run transcribe fix <words.json> "<the script>" [--out]  # keep the heard timings, replace the text with the script's words

Engines: OpenAI whisper-1 by default; ElevenLabs Scribe only when explicitly selected.
No provider fallback. WHISPER_API_KEY is preferred over the legacy OPENAI_API_KEY.
Output is {"engine","language","text","words":[{"text","start","end","speaker"}]}.
Cache reuse requires the same media, engine and request settings. Whisper's S0 is
a placeholder, not speaker diarization. Transcription does not judge voice naturalness.

Garble: an ASR model repairs garbled speech into fluent text (Scribe snapped "eleventeen million" back to the
correct figure, 2026-09-04), so a clean transcript is not proof. `compare` reports order-sensitive similarity,
words the clip repeats that the script says once, whether the last three script words close the clip in order, and
numbers that differ between script and transcript (the signatures that caught "Assistantsant", "posting-sing" and
"111.5 for 117.5"). It tolerates formatting ("$5,000" vs "five thousand dollars"). Listen to anything it flags.
`compare` returns `transcript_match` only for equal, nonempty normalized sequences;
otherwise `listen`, with ordered differences. Neither result certifies pronunciation.
`fix` is for captions: ASR misheard "illegible" for "eligible" and dropped a word; keep every timing, put the
script's words on them (an extra heard word is dropped). A script word the recognizer did not return as that word, whether
dropped or substituted, is marked `inferred: true` with the `heard` text: it is not evidence the take spoke it (nor that it
did not), `moments.py` refuses a marker on it and `compose.py` refuses captions that would show it, until someone listens and
records the correction with `fix ... --reviewed "<who, when, what was heard>"` (2026-09-25). Number spellings, a split brand
and articles are not flagged.
A clip whose audio peaks below -50 dBFS is refused before upload: Scribe bills for silence.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import read_brief, TaketwoError, env, sha1, spend, project_dir, budget_gate  # noqa: E402

SCRIBE = "https://api.elevenlabs.io/v1/speech-to-text"
WHISPER = "https://api.openai.com/v1/audio/transcriptions"


def peak_dbfs(wav: str) -> float:
    import array, math, wave
    peak = 0
    with wave.open(wav, "rb") as w:
        while True:
            frames = w.readframes(1 << 16)
            if not frames:
                break
            a = array.array("h", frames); peak = max(peak, max(a), -min(a))
    return 20 * math.log10(peak / 32768) if peak > 0 else float("-inf")


def to_wav(media: str, dest: str) -> None:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", media, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", dest], check=True, capture_output=True)


def scribe(wav: str, language: str | None, speakers: int | None) -> dict:
    data = {"model_id": "scribe_v1", "timestamps_granularity": "word", "diarize": "true", "tag_audio_events": "true"}
    if language:
        data["language_code"] = language
    if speakers:
        data["num_speakers"] = str(speakers)
    with open(wav, "rb") as f:
        r = requests.post(SCRIBE, headers={"xi-api-key": env("ELEVENLABS_API_KEY")}, data=data, files={"file": ("audio.wav", f, "audio/wav")}, timeout=600)
    if r.status_code >= 300:
        raise RuntimeError(f"scribe {r.status_code}: {r.text[:300]}")
    j = r.json()
    words = [{"text": w["text"].strip(), "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3), "speaker": w.get("speaker_id", "S0"), **({"type": "event"} if w.get("type") == "audio_event" else {})}
             for w in j.get("words", []) if w.get("type") in ("word", "audio_event") and w.get("text", "").strip()]
    return {"engine": "scribe", "language": j.get("language_code"), "text": j.get("text", ""), "words": words}


def whisper(wav: str, language: str | None) -> dict:
    data = {"model": "whisper-1", "response_format": "verbose_json", "timestamp_granularities[]": ["word", "segment"]}
    if language:
        data["language"] = language
    key = env("WHISPER_API_KEY", required=False) or env("OPENAI_API_KEY")
    with open(wav, "rb") as f:
        r = requests.post(WHISPER, headers={"Authorization": f"Bearer {key}"}, data=data, files={"file": ("audio.wav", f, "audio/wav")}, timeout=600)
    if r.status_code >= 300:
        detail = re.sub(r"sk-[A-Za-z0-9_-]+", "[redacted]", r.text.replace(key, "[redacted]"))
        raise TaketwoError(f"whisper {r.status_code}: {detail[:300]}")
    j = r.json()
    words = [{"text": w["word"].strip(), "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3), "speaker": "S0"} for w in j.get("words", []) if w.get("word", "").strip()]
    return {"engine": "whisper-1", "language": j.get("language"), "text": j.get("text", ""), "words": words, "segments": [{"start": s["start"], "end": s["end"], "text": s["text"].strip()} for s in j.get("segments", [])]}


def transcribe(media: str, out: str | None = None, engine: str = "whisper", language: str | None = None, speakers: int | None = None, project: Path | None = None) -> str:
    if engine not in ("whisper", "scribe"):
        raise TaketwoError("transcription engine must be whisper or scribe")
    if engine == "whisper" and speakers is not None:
        raise TaketwoError("whisper-1 does not diarize speakers; omit --speakers")
    media_p = Path(media)
    out_p = Path(out) if out else media_p.with_suffix(".words.json")
    if not language:  # the brief's language, when it names one: short clips get misdetected without it (a 5 s English line came back Portuguese)
        try:
            language = (read_brief(project or project_dir()) or {}).get("language") or None
        except Exception:
            language = None
    h = sha1(media)
    request = {"engine": engine, "language": language, "speakers": speakers}
    if out_p.exists():
        try:
            j = json.load(open(out_p))
            if j.get("sha1") == h and j.get("request") == request:
                return str(out_p)
        except Exception:
            pass
    with tempfile.TemporaryDirectory() as td:
        wav = f"{td}/a.wav"; to_wav(media, wav)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav], capture_output=True, text=True, check=True).stdout.strip() or 0)
        if peak_dbfs(wav) < -50:
            raise TaketwoError(f"{media_p.name}: audio peaks below -50 dBFS (silent); not uploading it for transcription")
        estimate = round(dur / 60 * 0.006 if engine == "whisper" else dur / 3600 * 0.40, 4)
        budget_gate(project or project_dir(), estimate, unit="usd")
        if engine == "scribe":
            j = scribe(wav, language, speakers)
            spend(project or project_dir(), "elevenlabs", "scribe", estimate, "usd", f"estimate; {media_p.name}")
        else:
            j = whisper(wav, language)
            spend(project or project_dir(), "openai", "whisper-1", estimate, "usd", f"estimate; {media_p.name}")
    j["sha1"] = h; j["media"] = str(media_p); j["duration"] = dur; j["request"] = request
    out_p.parent.mkdir(parents=True, exist_ok=True); out_p.write_text(json.dumps(j, indent=1))
    return str(out_p)


def pack(words: list[dict], gap: float = 0.5) -> str:
    lines = []; cur: list[dict] = []
    def flush():
        if cur:
            lines.append(f"[{cur[0]['start']:06.2f}-{cur[-1]['end']:06.2f}] {cur[0].get('speaker', 'S0')} " + " ".join(w["text"] for w in cur))
    for w in words:
        if cur and (w["start"] - cur[-1]["end"] >= gap or w.get("speaker") != cur[-1].get("speaker")):
            flush(); cur = []
        cur.append(w)
    flush()
    return "\n".join(lines)


def dossier(manifest: str | Path, out: str | Path, gap: float = 0.5) -> dict:
    """Join explicit cached source/transcript pairs, never transcribe or infer approval.

    Input: {"takes": [{"source": "clip.mp4", "transcript": "words.json",
      "label": "hook", "source_sha1": "optional expected hash",
      "transcript_sha1": "optional expected hash",
      "candidates": [{"label": "opening", "start": 0, "end": 2}],
      "notes": ["Supplied inspection/feedback with scope and attribution"]}], "notes": []}.
    Paths resolve against the input manifest. Outputs dossier.json and dossier.md.
    Reusing the output JSON as input checks its pinned source/transcript hashes.
    Cached sha1 binding proves file identity only, never pronunciation or approval.
    Legacy transcripts without sha1 remain explicitly unbound. Source IDs use the
    canonical path; take IDs also include the transcript path, never just basenames.
    A rebuild invalidates prior outputs after input/output safety checks. All inputs
    are rehashed before publication; changes during probing refuse the build.
    """
    import hashlib
    import math
    from _common import ffprobe

    read_hashes = {}

    def read_json(path):
        try:
            raw = path.read_bytes()
            read_hashes[path] = hashlib.sha1(raw).hexdigest()
            return json.loads(raw)
        except (OSError, ValueError) as e:
            raise TaketwoError(f"cannot read JSON {path}: {e}") from e

    def number(value, label):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise TaketwoError(f"{label} must be a finite number")
        return value

    def window(item, duration, label):
        start = number(item.get("start"), f"{label} start")
        end = number(item.get("end"), f"{label} end")
        if not 0 <= start <= end <= duration:
            raise TaketwoError(f"{label}: window [{start}, {end}] must fit media [0, {duration}]")
        return [start, end]

    def notes(value, label):
        if not isinstance(value, list) or any(not isinstance(n, (str, dict)) for n in value):
            raise TaketwoError(f"{label} notes must be a list of supplied strings or objects")
        return value

    manifest = Path(manifest).resolve()
    out = Path(out).resolve()
    published = [out / name for name in ("dossier.json", "dossier.md")]
    outputs = {path.resolve() for path in published}
    if manifest in outputs:
        raise TaketwoError("dossier output must not overwrite an input evidence file")

    def invalidate():
        for path in published:
            path.unlink(missing_ok=True)

    try:
        spec = read_json(manifest)
    except TaketwoError:
        invalidate()
        raise
    entries = spec.get("takes", []) if isinstance(spec, dict) else []
    for entry in entries if isinstance(entries, list) else []:
        for key in ("source", "transcript"):
            if isinstance(entry, dict) and isinstance(entry.get(key), str):
                if (manifest.parent / entry[key]).resolve() in outputs:
                    raise TaketwoError("dossier output must not overwrite an input evidence file")
    # Reserved published artifacts describe only a successful current build.
    # Refuse evidence collisions before removing a previous success.
    invalidate()
    if not isinstance(spec, dict) or not isinstance(spec.get("takes"), list) or not spec["takes"]:
        raise TaketwoError("dossier manifest needs a nonempty takes list")
    number(gap, "gap")
    if gap < 0:
        raise TaketwoError("gap must be >= 0")
    result = {"schema": "taketwo.take-dossier.v1", "input_manifest": str(manifest),
              "input_manifest_sha1": read_hashes[manifest], "notes": notes(spec.get("notes", []), "manifest"), "takes": []}
    seen = set()
    for index, entry in enumerate(spec["takes"]):
        if not isinstance(entry, dict):
            raise TaketwoError(f"take {index} must be an object")
        paths = {}
        hashes = {}
        for key in ("source", "transcript"):
            if not isinstance(entry.get(key), str) or not entry[key]:
                raise TaketwoError(f"take {index} needs explicit {key} path")
            path = (manifest.parent / entry[key]).resolve()
            if not path.is_file():
                raise TaketwoError(f"missing {key}: {path}")
            paths[key] = path
            hashes[key + "_sha1"] = sha1(path)
            if key + "_sha1" in entry and entry[key + "_sha1"] != hashes[key + "_sha1"]:
                raise TaketwoError(f"{key} hash changed: {path}")
        identity = str(paths["source"]) + "\n" + str(paths["transcript"])
        take_id = "take-" + hashlib.sha1(identity.encode()).hexdigest()[:16]
        if take_id in seen:
            raise TaketwoError(f"duplicate source/transcript pair: {identity}")
        seen.add(take_id)
        cached = read_json(paths["transcript"])
        if read_hashes[paths["transcript"]] != hashes["transcript_sha1"]:
            raise TaketwoError(f"transcript changed during dossier build: {paths['transcript']}")
        if not isinstance(cached, (dict, list)):
            raise TaketwoError(f"{paths['transcript']}: expected words object or list")
        meta = cached if isinstance(cached, dict) else {}
        words = meta.get("words") if isinstance(cached, dict) else cached
        if not isinstance(words, list):
            raise TaketwoError(f"{paths['transcript']}: words must be a list")
        binding = "unavailable: cached transcript has no source sha1"
        if "sha1" in meta:
            if meta["sha1"] != hashes["source_sha1"]:
                raise TaketwoError(f"cached transcript source sha1 does not match {paths['source']}")
            binding = "matched cached source sha1 (file identity only)"
        try:
            duration = ffprobe(paths["source"])["duration"]
        except (OSError, RuntimeError, subprocess.SubprocessError, ValueError) as e:
            raise TaketwoError(f"cannot probe media {paths['source']}: {e}") from e
        number(duration, "media duration")
        if duration <= 0:
            raise TaketwoError(f"media duration must be > 0: {paths['source']}")
        previous = -1
        for i, word in enumerate(words):
            if not isinstance(word, dict) or not isinstance(word.get("text"), str):
                raise TaketwoError(f"{take_id} word {i} requires text and timing")
            start, end = window(word, duration, f"{take_id} word/event {i}")
            if start < previous:
                raise TaketwoError(f"{take_id} word/event {i}: timestamps must be ordered by start")
            previous = start
            if "speaker" in word and word["speaker"] is not None and not isinstance(word["speaker"], str):
                raise TaketwoError(f"{take_id} word {i}: speaker must be a string or null")
            if not isinstance(word.get("dropped_windows", []), list):
                raise TaketwoError(f"{take_id} word {i}: dropped_windows must be a list")
            for dropped in word.get("dropped_windows", []):
                if not isinstance(dropped, list) or len(dropped) != 2:
                    raise TaketwoError(f"{take_id} word {i}: dropped_windows need [start, end] pairs")
                window(dict(zip(("start", "end"), dropped)), duration, f"{take_id} dropped word {i}")
        candidates = entry.get("candidates", [])
        if not isinstance(candidates, list):
            raise TaketwoError(f"{take_id}: candidates must be a list")
        for i, candidate in enumerate(candidates):
            if not isinstance(candidate, dict) or not isinstance(candidate.get("label"), str):
                raise TaketwoError(f"{take_id} candidate {i} needs label, start and end")
            start, end = window(candidate, duration, f"{take_id} candidate {i}")
            if start == end:
                raise TaketwoError(f"{take_id} candidate {i} must have positive duration")
        spoken = [w for w in words if w.get("type", "word") == "word"]
        events = [w for w in words if w.get("type", "word") != "word"]
        unresolved = [i for i, w in enumerate(words) if w.get("inferred") and not w.get("reviewed")]
        result["takes"].append({"take_id": take_id,
            "source_id": "source-" + hashlib.sha1(str(paths["source"]).encode()).hexdigest()[:16],
            "label": entry.get("label", paths["source"].name),
            **{k: str(v) for k, v in paths.items()}, **hashes,
            "media_duration": duration, "speech_span": [min(w["start"] for w in spoken), max(w["end"] for w in spoken)] if spoken else None,
            "source_binding": binding, "transcript_metadata": {k: v for k, v in meta.items() if k != "words"},
            "speakers": list(dict.fromkeys(w.get("speaker", "S0") for w in spoken)),
            "words": words, "events": events, "unresolved_inferred_indices": unresolved,
            "packed_speech": pack(spoken, gap), "candidates": candidates, "notes": notes(entry.get("notes", []), take_id)})
    # Finish validation before publishing any output.
    def compact(value):
        return json.dumps(value, ensure_ascii=False)
    lines = ["# Take dossier", "", "Cached ASR is navigation evidence, not listening or approval. Speaker labels are supplied ASR labels; Whisper S0 is a placeholder.", "",
             "Source binding checks cached source hashes only. Supplied notes retain their original scope; no review status is inferred.", ""]
    if result["notes"]:
        lines += ["Supplied dossier notes: " + compact(result["notes"]), ""]
    for take in result["takes"]:
        lines += [f"## {take['label']} ({take['take_id']})", "",
                  f"Source: [media](<{take['source']}>) | ID: {take['source_id']} | SHA1: {take['source_sha1']}",
                  f"Transcript: [cached words](<{take['transcript']}>) | SHA1: {take['transcript_sha1']}",
                  f"Media: {take['media_duration']:.3f}s | Speech span: {compact(take['speech_span'])} | Speakers: {compact(take['speakers'])}",
                  f"Binding: {take['source_binding']} | Unresolved inferred word indices: {compact(take['unresolved_inferred_indices'])}", "",
                  "```text", take["packed_speech"] or "(no speech words)", "```", ""]
        for name, values in (("Events", take["events"]), ("Inferred words (review notes preserved)", [w for w in take["words"] if w.get("inferred")]),
                             ("Candidate source ranges (seconds)", take["candidates"]), ("Supplied inspection / feedback notes", take["notes"])):
            if values:
                lines += [f"{name}: {compact(values)}", ""]
    expected = [("manifest", manifest, result["input_manifest_sha1"])]
    expected += [(key, Path(t[key]), t[key + "_sha1"]) for t in result["takes"] for key in ("source", "transcript")]
    out.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.TemporaryDirectory(prefix=".dossier-", dir=out) as staging:
            stage = Path(staging)
            (stage / "dossier.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
            (stage / "dossier.md").write_text("\n".join(lines))
            for kind, path, digest in expected:
                try:
                    current = sha1(path)
                except OSError as e:
                    raise TaketwoError(f"{kind} unavailable during dossier build: {path}") from e
                if current != digest:
                    raise TaketwoError(f"{kind} changed during dossier build: {path}")
            # The machine-readable manifest is the last published artifact.
            for name in ("dossier.md", "dossier.json"):
                (stage / name).replace(out / name)
    except (OSError, TaketwoError):
        invalidate()
        raise
    return result


UNITS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
         "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
         "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10, "eleventh": 11, "twelfth": 12,
         "thirteenth": 13, "fourteenth": 14, "fifteenth": 15, "sixteenth": 16, "seventeenth": 17, "eighteenth": 18, "nineteenth": 19}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
        "twentieth": 20, "thirtieth": 30, "fortieth": 40, "fiftieth": 50, "sixtieth": 60, "seventieth": 70, "eightieth": 80, "ninetieth": 90}
MULT = {"hundred": 100, "thousand": 1000, "million": 1_000_000, "billion": 1_000_000_000, "hundredth": 100, "thousandth": 1000, "millionth": 1_000_000}
NUMBERISH = set(UNITS) | set(TENS) | set(MULT) | {"point", "and", "oh"}


def _fmt(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else repr(round(x, 6))


NUMLIT = re.compile(r"^\d+(\.\d+)?$")


def words_to_digits(tokens: list[str]) -> list[str]:
    """Spoken numbers become digit strings so a heard line and a written script compare on the same footing:
    'four thousand five hundred' -> '4500', 'three hundred fifty nine point nine million' -> '359900000',
    'twenty twenty seven' -> '2027', 'thirty first' -> '31', '111.5 million' -> '111500000'. A '|' token (a comma in the
    text) ends a number run, so 'thirty first, twenty twenty seven' stays two numbers."""
    out: list[str] = []; i = 0
    def is_num(t): return t in NUMBERISH or bool(NUMLIT.match(t))
    while i < len(tokens):
        if not is_num(tokens[i]) or tokens[i] in ("and", "oh", "point"):
            out.append(tokens[i]); i += 1; continue
        total = 0.0; cur = 0.0; groups: list[float] = []; seen = False; oh = False; j = i
        def flush():
            nonlocal cur
            groups.append(cur); cur = 0.0
        while j < len(tokens) and is_num(tokens[j]):
            t = tokens[j]
            if t == "and":
                if seen and j + 1 < len(tokens) and is_num(tokens[j + 1]) and tokens[j + 1] != "and":
                    j += 1; continue
                break
            if t == "point":
                if seen and j + 1 < len(tokens) and tokens[j + 1] in UNITS and UNITS[tokens[j + 1]] < 10:
                    frac = ""; j += 1
                    while j < len(tokens) and tokens[j] in UNITS and UNITS[tokens[j]] < 10:
                        frac += str(UNITS[tokens[j]]); j += 1
                    cur = float(f"{int(cur)}.{frac}"); continue
                break
            if t == "oh":
                if seen and cur in (19, 20):
                    flush(); oh = True; j += 1; continue
                break
            seen = True
            if NUMLIT.match(t):
                if cur or total:
                    flush()
                cur = float(t)
            elif t in UNITS:
                u = UNITS[t]
                if cur == 0:
                    cur = float(u)
                elif (u < 10 and cur % 10 == 0 and cur % 100 != 0) or (u < 100 and cur >= 100 and cur % 100 == 0):
                    cur += u
                else:
                    flush(); cur = float(u)
            elif t in TENS:
                tv = TENS[t]
                if cur == 0:
                    cur = float(tv)
                elif cur >= 100 and cur % 100 == 0:
                    cur += tv
                else:
                    flush(); cur = float(tv)
            else:  # a multiplier
                m = MULT[t]
                if m == 100:
                    cur = (cur or 1) * 100
                else:
                    total += (cur or 1) * m; cur = 0.0
            j += 1
        if not seen:
            out.append(tokens[i]); i += 1; continue
        if cur or not groups:
            groups.append(cur)
        if total == 0 and len(groups) > 1:  # years said as two pairs: 'twenty thirteen and twenty nineteen', 'twenty oh five'
            merged: list[float] = []; k = 0
            while k < len(groups):
                g = groups[k]
                if g in (19, 20) and k + 1 < len(groups) and (10 <= groups[k + 1] < 100 or (oh and groups[k + 1] < 10)):
                    merged.append(g * 100 + groups[k + 1]); k += 2
                else:
                    merged.append(g); k += 1
            out += [_fmt(g) for g in merged]
        else:
            out.append(_fmt(total + sum(groups)))
        i = j
    return out


def norm_tokens(text: str) -> list[str]:
    t = text.lower().replace("&", " and ").replace("-", " ")
    t = re.sub(r"(\d),(\d)", r"\1\2", t)  # 4,500 -> 4500 before punctuation is stripped
    t = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", t)  # 31st -> 31
    t = re.sub(r"[,;:]", " | ", t)  # a pause mark ends a number run
    t = re.sub(r"'s\b", "", t)  # possessives: BrightLedger's -> brightledger
    t = re.sub(r"[$%!?\"()\[\]]", " ", t).replace("'", "")
    t = re.sub(r"(?<!\d)\.|\.(?!\d)", " | ", t)  # sentence dots end a run too; decimal points stay
    toks = words_to_digits([x for x in t.split() if x])
    return [x for x in toks if x and x not in ("dollars", "dollar", "|")]


def join_compounds(a: list[str], b: list[str]) -> list[str]:
    """Two adjacent tokens in a that the other side writes as one word become that word ('bright ledger' -> 'brightledger'),
    so a brand the ASR splits is not a missing word and a re-render is not spent on a correct clip."""
    other = set(b); out: list[str] = []; i = 0
    while i < len(a):
        if i + 1 < len(a) and a[i] + a[i + 1] in other and a[i] + a[i + 1] not in ("|",):
            out.append(a[i] + a[i + 1]); i += 2
        else:
            out.append(a[i]); i += 1
    return out


def compare(words: list[dict], script: str) -> dict:
    heard = norm_tokens(" ".join(w["text"] for w in words if w.get("type", "word") == "word")); want = norm_tokens(script)
    heard = join_compounds(heard, want); want = join_compounds(want, heard)
    sm = difflib.SequenceMatcher(a=want, b=heard, autojunk=False)
    ratio = round(sm.ratio(), 3)
    differences = [{"operation": op, "script_tokens": [i, j], "heard_tokens": [k, l],
                    "script": " ".join(want[i:j]), "heard": " ".join(heard[k:l])}
                   for op, i, j, k, l in sm.get_opcodes() if op != "equal"]
    content = [x for x in want if len(x) > 3]
    dup = sorted({x for x in content if heard.count(x) > want.count(x)})
    tail = want[-3:]
    tail_ok = heard[-len(tail):] == tail if tail else True
    missing = [x for x in want if x not in heard]; extra = [x for x in heard if x not in want]
    nums_want = [x for x in want if NUMLIT.match(x)]; nums_heard = [x for x in heard if NUMLIT.match(x)]
    number_mismatch = [x for x in nums_want if x not in nums_heard] + [x for x in nums_heard if x not in nums_want]
    return {"similarity": ratio, "duplicated_words": dup, "tail_closes_in_order": tail_ok, "number_mismatch": number_mismatch, "missing": missing[:20], "extra": extra[:20],
            "verdict": "transcript_match" if want and heard and not differences else "listen",
            "scope": "transcript_text_only", "pronunciation": "unverified", "differences": differences,
            "heard": " ".join(w["text"] for w in words)}


def _equivalent(heard_text: str, want_text: str) -> bool:
    """The same words under the recognizer's normal drift: numbers as digits or words ('$100' / 'a hundred dollars', '30' /
    'thirty'), a brand split or joined ('BrightLedger' / 'Bright Ledger'), punctuation and case, and the articles a, an, the."""
    a = norm_tokens(heard_text); b = norm_tokens(want_text)
    a = join_compounds(a, b); b = join_compounds(b, a)
    skip = {"a", "an", "the"}
    return [x for x in a if x not in skip] == [x for x in b if x not in skip]


def fix_words(words: list[dict], script: str, reviewed: str | None = None) -> list[dict]:
    """Keep every heard timing, put the script's words on them. Timings come from the audio, text from the script.

    Provenance (2026-09-25): a script word that the recognizer did not return as that word carries `inferred: true` and
    `heard` (the recognizer's text for that slot, "" when the word was inserted into a neighbour's slot). That covers
    substitutions and insertions ('we saw offers today' fixed to 'we found thirty eight claims today' marks found, thirty,
    eight and claims) and DELETIONS: a recognized word the script drops ('you do not qualify' fixed to 'you do qualify')
    marks the neighbouring kept word with `dropped: ["not"]`, because the audio may well say it (the recognizer can also
    invent a word, which is why a listening decides, not the script). The recognizer's normal drift is not flagged, judged on
    the words around the change: '$100' shown as 'a hundred dollars', '30' as 'thirty', 'BrightLedger' as 'Bright Ledger',
    punctuation, case, the articles a, an, the.

    `heard` is the ROOT recognized text and survives successive corrections: a word already marked keeps its original
    `heard`, never the last script's text. A `reviewed` note (who listened, when, what they heard) is recorded on the words
    marked in THIS call when `reviewed` is passed, and on an earlier correction this script keeps as written only when that
    correction has no note yet (the usual flow: fix, listen, fix again with --reviewed); an earlier correction's own note is
    never replaced by a later note about other words. A note survives only while the corrected text stays the same word (or
    its normalisation); change the word and the old listening is dropped, because it confirmed something else; put the
    recognized word back and the slot is plain again. A deleted word keeps its own timing in `dropped_windows` ([[start, end],
    ...] in `dropped` order) on the word it is pinned to; to undo a DELETION re-run fix from the recognizer's own words.
    moments.py refuses a marker on an unreviewed inferred word and compose.py refuses captions that would show one; a source
    cut (the interval removed from words and audio together) leaves no delete to flag."""
    heard = [w for w in words if w.get("type", "word") == "word"]
    want = script.split()
    def root(w):  # the recognizer's own text for a slot, through any number of corrections
        return w.get("heard", "") if w.get("inferred") else w["text"]
    a = [norm_tokens(w["text"]) or [w["text"].lower()] for w in heard]; a = [x[0] for x in a]
    b = [norm_tokens(x) or [x.lower()] for x in want]; b = [x[0] for x in b]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False); out: list[dict] = []
    pending: dict = {}   # a deletion waiting to be pinned on the next kept word

    def emit(base_word: dict, text: str, mark: dict) -> dict:
        """One output word: timings from base_word, text from the script, provenance decided here (never inherited blindly)."""
        prior_inferred = base_word.get("inferred"); prior_heard = base_word.get("heard", ""); prior_reviewed = base_word.get("reviewed")
        prior_text = base_word["text"]; prior_dropped = base_word.get("dropped"); prior_windows = base_word.get("dropped_windows")
        w = {k: v for k, v in base_word.items() if k not in ("inferred", "heard", "reviewed", "dropped", "dropped_windows")}
        w["text"] = text
        restated = bool(prior_inferred) and not mark and _equivalent(prior_text, text)      # this call keeps an earlier correction as written
        if prior_inferred and not mark and not prior_dropped and not restated and _equivalent(prior_heard, text):
            return w                                                                          # the script went back to the recognized word: nothing is inferred any more
        inferred = bool(mark.get("inferred")) or bool(prior_inferred)
        if inferred:
            w["inferred"] = True
            w["heard"] = mark["heard"] if "heard" in mark else prior_heard
            if mark.get("dropped"):
                w["dropped"] = mark["dropped"]
                if mark.get("dropped_windows"):
                    w["dropped_windows"] = mark["dropped_windows"]
            elif restated and prior_dropped:
                w["dropped"] = prior_dropped
                if prior_windows:
                    w["dropped_windows"] = prior_windows
            if reviewed and (mark.get("inferred") or mark.get("dropped")):
                w["reviewed"] = reviewed                # a listening of the words this call changed
            elif restated and prior_reviewed:
                w["reviewed"] = prior_reviewed          # the same correction, re-stated: its own listening covers it; a new note about other words does not replace it
            elif restated and reviewed:
                w["reviewed"] = reviewed                # an earlier correction with no listening yet: this call's note covers it
            # a changed word, or a new deletion pinned here: the old listening confirmed something else and is dropped
        return w

    def take_pending(m: dict) -> dict:
        nonlocal pending
        if pending:
            m = dict(m); m["inferred"] = True; m["dropped"] = pending["dropped"]; m["dropped_windows"] = pending["windows"]
            m["heard"] = (pending["heard"] + " " + m.get("heard", "")).strip() if "heard" in m else pending["heard"]
            pending = {}
        return m

    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k, i in enumerate(range(i1, i2)):
                m = take_pending({}) if k == 0 else {}
                if m and "heard" not in m:
                    m["heard"] = (m.get("heard", "") + " " + root(heard[i])).strip()
                elif m:
                    m["heard"] = (m["heard"] + " " + root(heard[i])).strip()
                out.append(emit(heard[i], want[j1 + k], m))
            continue
        if tag == "delete":
            heard_ctx = " ".join(root(w) for w in heard[max(0, i1 - 1):min(len(heard), i2 + 1)])
            want_ctx = " ".join(want[max(0, j1 - 1):min(len(want), j1 + 1)])
            if not _equivalent(heard_ctx, want_ctx):
                dropped = [heard[i]["text"] for i in range(i1, i2)]
                windows_ = [[heard[i].get("start"), heard[i].get("end")] for i in range(i1, i2)]   # the deleted slots keep their own timing
                if pending:
                    pending["dropped"] += dropped; pending["windows"] += windows_; pending["heard"] = (pending["heard"] + " " + " ".join(root(heard[i]) for i in range(i1, i2))).strip()
                else:
                    pending = {"dropped": dropped, "windows": windows_, "heard": " ".join(root(heard[i]) for i in range(i1, i2))}
            continue
        # replace or insert: judged with one heard word and one script word of context on each side, against the ROOT heard text
        heard_ctx = " ".join(root(w) for w in heard[max(0, i1 - 1):min(len(heard), i2 + 1)])
        want_ctx = " ".join(want[max(0, j1 - 1):min(len(want), j2 + 1)])
        mark: dict = {}
        if not _equivalent(heard_ctx, want_ctx):
            mark = {"inferred": True, "heard": " ".join(root(w) for w in heard[i1:i2])}
        if tag == "replace":
            slots = heard[i1:i2]; texts = want[j1:j2]
            if len(slots) == len(texts):
                for k, (s_, t) in enumerate(zip(slots, texts)):
                    m = dict(mark)
                    if not mark:  # an equivalent re-statement of an earlier correction keeps its provenance
                        m = {}
                    out.append(emit(s_, t, take_pending(m) if k == 0 else m))
            else:  # spread the script words evenly across the heard span
                t0, t1 = slots[0]["start"], slots[-1]["end"]; step = (t1 - t0) / max(1, len(texts))
                for k, t in enumerate(texts):
                    base_word = {**slots[0], "start": round(t0 + k * step, 3), "end": round(t0 + (k + 1) * step, 3)}
                    out.append(emit(base_word, t, take_pending(dict(mark)) if k == 0 else dict(mark)))
        else:  # insert: script words the recognizer did not return; split the previous slot (or the next)
            anchor = out[-1] if out else (heard[i1] if i1 < len(heard) else None)
            if anchor is None:
                continue
            texts = want[j1:j2]; t0, t1 = anchor["start"], anchor["end"]; n = len(texts) + 1; step = (t1 - t0) / n
            anchor["end"] = round(t0 + step, 3)
            for k, t in enumerate(texts):
                base_word = {kk: v for kk, v in anchor.items() if kk not in ("inferred", "heard", "reviewed", "dropped", "dropped_windows")}
                base_word.update({"start": round(t0 + (k + 1) * step, 3), "end": round(t0 + (k + 2) * step, 3)})
                m = dict(mark) if mark else {}
                if not mark:
                    m = {}
                out.append(emit(base_word, t, take_pending(m) if k == 0 else m))
    if pending and out:  # a deletion at the very end pins to the last kept word
        last = out[-1]; last["inferred"] = True; last["dropped"] = last.get("dropped", []) + pending["dropped"]
        last["dropped_windows"] = last.get("dropped_windows", []) + pending["windows"]
        last["heard"] = (last.get("heard", root(heard[-1]) if heard else "") + " " + pending["heard"]).strip()
        last.pop("reviewed", None)
    return out


def main() -> None:
    try:
        _main()
    except TaketwoError as e:
        sys.exit(f"refused: {e}")


def _main() -> None:
    argv = sys.argv[1:]
    if argv and argv[0] == "dossier":
        ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("manifest"); ap.add_argument("--out", required=True); ap.add_argument("--gap", type=float, default=0.5); a = ap.parse_args(argv)
        dossier(a.manifest, a.out, a.gap); print(Path(a.out) / "dossier.md"); return
    if argv and argv[0] == "pack":
        ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("words"); ap.add_argument("--gap", type=float, default=0.5); a = ap.parse_args(argv)
        j = json.load(open(a.words)); print(pack(j["words"] if isinstance(j, dict) else j, a.gap)); return
    if argv and argv[0] == "compare":
        j = json.load(open(argv[1])); print(json.dumps(compare(j["words"] if isinstance(j, dict) else j, argv[2]), indent=2)); return
    if argv and argv[0] == "shift":
        ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("words"); ap.add_argument("seconds", type=float); ap.add_argument("--out"); a = ap.parse_args(argv)
        j = json.load(open(a.words)); ws = j["words"] if isinstance(j, dict) else j
        out = [{**w, "start": round(w["start"] + a.seconds, 3), "end": round(w["end"] + a.seconds, 3)} for w in ws]
        Path(a.out or a.words).write_text(json.dumps({"words": out}, indent=1)); print(a.out or a.words); return
    if argv and argv[0] == "fix":
        ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("words"); ap.add_argument("script"); ap.add_argument("--out"); ap.add_argument("--reviewed", help="a note that someone listened to the take and confirmed the script words the recognizer did not return (who, when, what was heard); recorded on each inferred word as `reviewed`, which lets markers bind to it and captions show it"); a = ap.parse_args(argv)
        j = json.load(open(a.words)); ws = j["words"] if isinstance(j, dict) else j
        fixed = fix_words(ws, Path(a.script).read_text() if Path(a.script).exists() else a.script, a.reviewed)
        outp = a.out or a.words.replace(".json", ".fixed.json"); Path(outp).write_text(json.dumps({**(j if isinstance(j, dict) else {}), "words": fixed, "fixed_from_script": True}, indent=1)); print(outp, len(fixed), "words"); return
    if argv and argv[0] == "batch":
        ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("dir"); ap.add_argument("--workers", type=int, default=4); ap.add_argument("--engine", default="whisper"); a = ap.parse_args(argv)
        from concurrent.futures import ThreadPoolExecutor
        files = sorted(p for p in Path(a.dir).iterdir() if p.suffix.lower() in (".mp4", ".mov", ".webm", ".m4v", ".mp3", ".wav", ".m4a"))
        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            for out in ex.map(lambda f: transcribe(str(f), None, a.engine), files):
                print(out)
        return
    if argv and argv[0] == "merge":
        out = argv[1]; allw = []
        for spec in argv[2:]:
            f, at = spec.rsplit("@", 1); j = json.load(open(f)); ws = j["words"] if isinstance(j, dict) else j
            allw += [{**w, "start": round(w["start"] + float(at), 3), "end": round(w["end"] + float(at), 3)} for w in ws if w.get("type", "word") == "word"]
        allw.sort(key=lambda w: w["start"]); Path(out).write_text(json.dumps({"words": allw}, indent=1)); print(out, len(allw), "words"); return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("media"); ap.add_argument("--out"); ap.add_argument("--engine", default="whisper", choices=["scribe", "whisper"]); ap.add_argument("--language"); ap.add_argument("--speakers", type=int); ap.add_argument("--project")
    a = ap.parse_args(argv)
    p = transcribe(a.media, a.out, a.engine, a.language, a.speakers, project_dir(a.project) if a.project else None)
    j = json.load(open(p)); print(p); print(pack(j["words"]))


if __name__ == "__main__":
    main()
