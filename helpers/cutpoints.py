"""Where to cut so a seam sounds clean: word edges from an accurate transcript, checked against the audio itself.

    scripts/taketwo run cutpoints plan <clip.mp4> <words.json> [--keep 0:13] [--pre 0.05] [--post 0.08]
    scripts/taketwo run cutpoints seams <video.mp4> <t1> <t2> ... [--words words.json]

Rules, taken from video-use (browser-use/video-use `SKILL.md`, read 2026-09-18) and measured here the same day:
- Audio first. Cut candidates are word boundaries and silence gaps; never cut inside a word (video-use hard rule 6).
- Padding that shipped in video-use's launch video: 50 ms before the first kept word, 80 ms after the last; stay inside 30 to 200 ms.
- Gaps: 400 ms or more are the cleanest cut targets, 150 to 400 ms need a look, under 150 ms is mid-phrase and unsafe.
- Whisper-1 word times were early by 0.24 s on one onset and late by 0.16 to 0.22 s on two others in an app-ad clone; ElevenLabs Scribe
  matched the energy onsets within 30 ms. Take edges from Scribe (`transcribe.py ... --engine scribe`) or verify them with `onset()` here.
- When a word follows the last kept word, cut in the quietest 40 ms of the gap, not at the next word's transcript start.
- Audio events are beats (video-use): a Scribe event such as (laughs), (gasps) or (applause) right after the last kept word
  belongs to the line, so the out point extends past it; a seam inside an event is flagged.
Every number is measured on the clip; nothing is clamped silently.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import TaketwoError  # noqa: E402

SR = 16000
CLEAN, CHECK, UNSAFE = "clean (>= 400 ms)", "check (150 to 400 ms)", "unsafe (< 150 ms, mid-phrase)"


def pcm(path: str, start: float = 0.0, duration: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0.0, start):.3f}"]
    if duration is not None:
        cmd += ["-t", f"{max(0.0, duration):.3f}"]
    cmd += ["-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def envelope_db(a: np.ndarray, hop: float = 0.01, win: float = 0.02) -> np.ndarray:
    """RMS level in dBFS every `hop` seconds over `win` windows (video-use's timeline_view envelope, in dB)."""
    n, h = int(win * SR), int(hop * SR)
    if len(a) < n:
        return np.array([])
    rms = np.array([np.sqrt(np.mean(a[i:i + n] ** 2)) for i in range(0, len(a) - n + 1, h)])
    return 20 * np.log10(np.maximum(rms, 1e-6))


def quiet_point(path: str, lo: float, hi: float, win: float = 0.04) -> float:
    """Centre of the quietest `win` seconds between lo and hi."""
    if hi <= lo:
        raise TaketwoError(f"quiet_point needs lo < hi, got {lo} and {hi}")
    a = pcm(path, lo, hi - lo); n, h = int(win * SR), SR // 100
    if len(a) <= n:
        return round((lo + hi) / 2, 3)
    rms = [float(np.sqrt(np.mean(a[i:i + n] ** 2))) for i in range(0, len(a) - n, h)]
    i = int(np.argmin(rms)); return round(lo + (i * h + n / 2) / SR, 3)


def onset(path: str, near: float, lookback: float = 0.35, lookahead: float = 0.15, rise_db: float = 12.0) -> float:
    """First time after `near - lookback` where the level rises `rise_db` above the local floor and stays there for 30 ms."""
    lo = max(0.0, near - lookback); a = pcm(path, lo, lookback + lookahead); db = envelope_db(a)
    if len(db) < 4:
        return round(near, 3)
    floor = float(np.percentile(db, 10)); peak = float(np.percentile(db, 97))
    thr = max(floor + rise_db, peak - 18.0)  # a breath sits 20 to 25 dB under the word; floor + 12 dB alone fired on breaths and left 0.4 s pauses at two seams (2026-09-18)
    for i in range(len(db) - 3):
        if db[i] > thr and db[i + 1] > thr and db[i + 2] > thr:
            return round(lo + i * 0.01, 3)
    return round(near, 3)


def release(path: str, near: float, lookahead: float = 0.6, rise_db: float = 12.0) -> float:
    """First time after `near - 0.05` where the level has fallen back to the floor for 30 ms: where the last word actually ends.
    Scribe marks word ends a little early; cutting at end + 80 ms clipped the decay of "ago" and "information" (seam check, 2026-09-18)."""
    lo = max(0.0, near - 0.05); a = pcm(path, lo, lookahead + 0.05); db = envelope_db(a)
    if len(db) < 4:
        return round(near, 3)
    floor = float(np.percentile(db, 10)); peak = float(np.percentile(db, 97)); thr = max(floor + rise_db, peak - 18.0)
    for i in range(len(db) - 3):
        if db[i] < thr and db[i + 1] < thr and db[i + 2] < thr:
            return round(lo + i * 0.01, 3)
    return round(near, 3)


def gap_class(gap: float) -> str:
    return CLEAN if gap >= 0.4 else CHECK if gap >= 0.15 else UNSAFE


def plan(path: str, words: list[dict], keep: tuple[int, int] | None = None, pre: float = 0.05, post: float = 0.08) -> dict:
    """Trim points for one take: keep words[keep[0]:keep[1]] (all by default)."""
    ws = [w for w in words if w.get("type", "word") == "word"]
    if not ws:
        raise TaketwoError(f"no words for {path}")
    i0, i1 = (0, len(ws)) if keep is None else keep
    if not (0 <= i0 < i1 <= len(ws)):
        raise TaketwoError(f"keep {keep} outside 0..{len(ws)}")
    if not (0.03 <= pre <= 0.2 and 0.03 <= post <= 0.2):
        raise TaketwoError("padding must stay inside video-use's 30 to 200 ms window")
    first, last = ws[i0], ws[i1 - 1]
    start_onset = onset(path, float(first["start"]))
    if i0 > 0:
        cut_in = quiet_point(path, float(ws[i0 - 1]["end"]) - 0.05, start_onset); in_gap = gap_class(start_onset - float(ws[i0 - 1]["end"]))
    else:
        cut_in = round(max(0.0, start_onset - pre), 3); in_gap = "start of take"
    nxt = float(ws[i1]["start"]) if i1 < len(ws) else None
    # a reaction right after the last kept word is part of its beat: keep it (extend past the event), never cut into it
    tail = [e for e in words if e.get("type") == "event" and float(last["end"]) - 0.05 <= float(e["start"]) <= float(last["end"]) + 0.8
            and (nxt is None or float(e["start"]) < nxt)]
    end_ref = max([float(last["end"])] + [float(e["end"]) for e in tail])
    if nxt is not None:
        cut_out = quiet_point(path, end_ref - 0.05, nxt); out_gap = gap_class(nxt - end_ref)
    else:
        cut_out = round(max(end_ref, release(path, end_ref)) + post, 3); out_gap = "end of take"  # pad after the measured release, not the transcript end
    return {"in": cut_in, "out": cut_out, "first_word": first.get("text"), "first_onset": start_onset, "transcript_start": float(first["start"]),
            "last_word": last.get("text"), "in_gap": in_gap, "out_gap": out_gap, "kept_events": [e.get("text") for e in tail]}


def seams(video: str, cuts: list[float], words: list[dict] | None = None, pre_ms: float = 0.04, pause_flag: float = 0.4) -> list[dict]:
    """For each seam of a finished cut: is speech still sounding in the last 40 ms before it, how long until speech resumes, and is there a pop."""
    a = pcm(video); db = envelope_db(a); floor = float(np.percentile(db, 10)); thr = floor + 12
    out = []
    for c in cuts:
        i = int(c * 100); before = db[max(0, i - int(pre_ms * 100)):i]; after = db[i:]
        speaking_before = bool(len(before) and float(np.max(before)) > thr)
        j = next((k for k, v in enumerate(after) if v > thr), None); pause = round(j * 0.01, 3) if j is not None else None
        s = int(c * SR); w = 160; pop = float(np.max(np.abs(a[s - w:s + w]))) if s - w >= 0 and s + w <= len(a) else 0.0
        ref = float(np.percentile(np.abs(a[max(0, s - SR):s + SR]), 99)) if len(a) else 0.0
        flags = []
        inside = [w.get("text") for w in (words or []) if w.get("type") == "event" and float(w["start"]) + 0.02 < c < float(w["end"]) - 0.02]
        if inside:
            flags.append(f"cut inside an audio event {inside[0]}: a reaction is a beat, extend past it")
        if speaking_before:
            flags.append("speech still sounding in the last 40 ms before the cut (a clipped onset or tail)")
        if pause is not None and pause > pause_flag:
            flags.append(f"{pause:.2f} s of silence after the cut before speech resumes")
        if ref and pop > ref * 1.5:
            flags.append("waveform spike at the seam (pop)")
        out.append({"cut": c, "speech_before": speaking_before, "pause_after_s": pause, "peak_at_seam": round(pop, 3), "flags": flags})
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("clip"); p.add_argument("words"); p.add_argument("--keep"); p.add_argument("--pre", type=float, default=0.05); p.add_argument("--post", type=float, default=0.08)
    s = sub.add_parser("seams"); s.add_argument("video"); s.add_argument("cuts", nargs="+", type=float); s.add_argument("--words")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "plan":
            words = json.load(open(a.words))["words"]; keep = tuple(int(x) for x in a.keep.split(":")) if a.keep else None
            print(json.dumps(plan(a.clip, words, keep, a.pre, a.post), indent=1))
        else:
            words = json.load(open(a.words))["words"] if a.words else None
            print(json.dumps(seams(a.video, a.cuts, words), indent=1))
    except TaketwoError as e:
        print(f"refused: {e}"); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
