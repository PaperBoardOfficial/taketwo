"""Stand-ins for listening: what an agent that cannot hear can still check about voices and takes.

    scripts/taketwo run audio_view view a.wav b.wav --labels "Brad" "Designed" [--start 0 --end 3] [--words a.json b.json] --out cmp.png
    scripts/taketwo run audio_view profile a.wav [b.wav ...] [--label NAME]      # numbers for one voice (several files = one voice)
    scripts/taketwo run audio_view distinct-voices host=VOICE_ID goggles=VOICE_ID cap=VOICE_ID --out check/voices.wav --project projects/AD
    scripts/taketwo run audio_view distinct host=h1.wav goggles=g1.wav cap=c1.wav --out reel.wav --project projects/AD   # same-route clips only

view   Stacked rows on one time and frequency scale, one per take: log-frequency spectrogram (50 Hz-5 kHz, each row
       normalised to its own peak) with the pitch contour drawn on it, then the waveform, word labels and audio events.
       Compare takes of the SAME line: heavy bands below ~150 Hz read as chest/"deep", energy in 1-4 kHz as bright, clean
       black between words as dry, a continuous low band as rumble, a jagged pitch line as cracks and breaks.
profile Pitch (median, p10/p90, range in semitones, breaks per second) plus timbre on voiced frames only: brightness
       (spectral centroid 80 Hz-5 kHz), body share (energy below 500 Hz), tilt (2-5 kHz vs 80 Hz-1 kHz, dB) and
       periodicity (higher = steadier, more "perfect"). Compare only takes of the same words: preview texts differ
       in content and laughs, and that alone moves these numbers.
distinct-voices  Are these voices different people? Every voice reads the same two neutral sentences through the same cheap
       model (eleven_flash_v2_5, about $0.02 a voice), interleaved into one reel, then Scribe diarization (about $0.007 a
       minute) reports which voices it hears as one speaker. Same words and the same route leave only the voice to differ.
distinct Diarization of existing clips (label=path). It only compares voices when every clip went through the same route
       and conditions. Mixing clean TTS lines with speech converted from location takes splits by condition instead: on the
       pool-ad reel it merged Cap with Goggles even when Cap's lines were converted into the host's own voice.

Evidence (fintech pool ad, 2026-10-15, same Goggles lines converted into each voice): the user's verdicts ranked the
same way as brightness, body share, tilt and breaks. Brad ("too deep and perfect") had 347 Hz centroid, 0.93 body,
-21 dB tilt, 1.7 breaks/s. The accepted design had 587 Hz, 0.77, -13 dB, 7.3 breaks/s. `view` showed an added gasp buried in
a splash's broadband burst. A mixed-route `distinct` reel falsely merged Cap with Goggles; `distinct-voices` then separated all
four voices. These are measures, not hearing: hand the files to the user, and never certify a voice from numbers or
pictures alone.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from measure import pitch_track  # noqa: E402

SR = 16000; HOP = 0.02; FMIN, FMAX = 50, 5000


def load(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, np.float32).copy()


def voiced_spectra(x: np.ndarray, ts: np.ndarray, voiced: np.ndarray, n: int = 1024):
    win = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / SR)
    for t, v in zip(ts, voiced):
        a = int(t * SR); seg = x[a:a + n]
        if v and len(seg) == n:
            yield fr, np.abs(np.fft.rfft(seg * win)) ** 2


def profile(paths: list[str]) -> dict:
    """Pitch and timbre of one voice across one or more files (voiced frames only)."""
    from voice import pitch_stats
    x = np.concatenate([load(p) for p in paths]); ts, f0, per = pitch_track(x)
    v = ~np.isnan(f0); out = {"seconds": round(len(x) / SR, 2), **pitch_stats(f0)}
    cents, body, tilt = [], [], []
    for fr, s in voiced_spectra(x, ts, v):
        band = (fr >= 80) & (fr <= FMAX); tot = s[band].sum() + 1e-12
        cents.append((fr[band] * s[band]).sum() / tot)
        body.append(s[(fr >= 80) & (fr < 500)].sum() / tot)
        tilt.append(10 * np.log10((s[(fr >= 2000) & (fr < FMAX)].sum() + 1e-12) / (s[(fr >= 80) & (fr < 1000)].sum() + 1e-12)))
    if cents:
        out.update({"brightness_hz": round(float(np.median(cents))), "body_share": round(float(np.median(body)), 2),
                    "tilt_db": round(float(np.median(tilt)), 1), "periodicity": round(float(np.median(per[v])), 3)})
    return out


def _font(size: int):
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def _row(path: str, label: str, start: float, secs: float, words_path: str | None, W: int, SH: int = 260, PH: int = 70) -> Image.Image:
    x = load(path)[int(start * SR):int((start + secs) * SR)]
    x = np.pad(x, (0, max(0, int(secs * SR) - len(x))))
    n, hop = 1024, int(HOP * SR / 2); win = np.hanning(n); fr = np.fft.rfftfreq(n, 1 / SR)
    S = np.array([np.abs(np.fft.rfft(x[i:i + n] * win)) for i in range(0, max(1, len(x) - n), hop)]).T
    S = 20 * np.log10(S + 1e-6); S = np.clip((S - (S.max() - 70)) / 70, 0, 1)
    ys = np.geomspace(FMIN, FMAX, SH); idx = np.searchsorted(fr, ys).clip(0, S.shape[0] - 1)
    g = S[idx][::-1]
    rgb = np.stack([g ** 0.6, g ** 1.5, g ** 4 * 0.6 + 0.15 * g], -1)
    spec = Image.fromarray((rgb * 255).astype(np.uint8)).resize((W, SH)); d = ImageDraw.Draw(spec); small = _font(11)
    yf = lambda f: SH - 1 - int(np.log(f / FMIN) / np.log(FMAX / FMIN) * (SH - 1))
    for f in (100, 200, 500, 1000, 2000, 4000):
        d.line([(0, yf(f)), (W, yf(f))], fill=(85, 85, 85)); d.text((4, yf(f) - 13), f"{f} Hz", fill=(210, 210, 210), font=small)
    ts, f0, _ = pitch_track(x)
    prev = None
    for t, f in zip(ts, f0):
        p = None if np.isnan(f) else (int(t / secs * W), yf(f))
        if p and prev:
            d.line([prev, p], fill=(80, 220, 255), width=3)
        prev = p
    wave = Image.new("RGB", (W, PH), (20, 20, 20)); dw = ImageDraw.Draw(wave)
    step = max(1, len(x) // W); env = np.array([np.abs(x[i * step:(i + 1) * step]).max() if (i + 1) * step <= len(x) else 0 for i in range(W)])
    m = env.max() or 1
    for i, e in enumerate(env):
        h = int(e / m * (PH / 2 - 4)); dw.line([(i, PH // 2 - h), (i, PH // 2 + h)], fill=(160, 160, 160))
    if words_path:
        ws = json.load(open(words_path)); ws = ws["words"] if isinstance(ws, dict) else ws
        for w in ws:
            if start <= w["start"] < start + secs:
                xx = int((w["start"] - start) / secs * W); ev = w.get("type") == "event"
                dw.line([(xx, 0), (xx, PH)], fill=(255, 170, 60) if ev else (90, 140, 90))
                dw.text((xx + 2, 2 if not ev else PH - 14), w["text"], fill=(255, 190, 90) if ev else (230, 230, 230), font=small)
    pr = profile([path]) if secs >= 0.5 else {}
    head = f"{label}   pitch {pr.get('pitch_median_hz')} Hz, range {pr.get('pitch_range_st')} st, breaks {pr.get('pitch_breaks_per_s')}/s   " \
           f"brightness {pr.get('brightness_hz')} Hz, body {pr.get('body_share')}, tilt {pr.get('tilt_db')} dB (whole file)"
    out = Image.new("RGB", (W, SH + PH + 28), (12, 12, 12)); out.paste(spec, (0, 28)); out.paste(wave, (0, 28 + SH))
    ImageDraw.Draw(out).text((6, 6), head, fill=(255, 255, 255), font=_font(15))
    return out


def view(paths: list[str], labels: list[str] | None, out: str, start: float = 0.0, end: float | None = None,
         words: list[str] | None = None, width: int = 1400) -> str:
    labels = labels or [Path(p).stem for p in paths]; words = words or [None] * len(paths)
    if len(labels) != len(paths) or len(words) != len(paths):
        raise SystemExit("give one label (and one --words file, if any) per audio file")
    secs = (end - start) if end else max(len(load(p)) / SR for p in paths) - start
    rows = [_row(p, l, start, secs, w, width) for p, l, w in zip(paths, labels, words)]
    canvas = Image.new("RGB", (width, sum(r.height for r in rows)), (0, 0, 0)); y = 0
    for r in rows:
        canvas.paste(r, (0, y)); y += r.height
    Path(out).parent.mkdir(parents=True, exist_ok=True); canvas.save(out); return out


def speaker_map(table: list[dict], words: list[dict]) -> dict:
    """Which diarized speaker each labelled clip's words got; labels whose main speaker is shared are merged."""
    per = defaultdict(Counter)
    for w in words:
        if w.get("type") == "event":
            continue
        mid = (w["start"] + w["end"]) / 2
        seg = next((r for r in table if r["start"] - 0.05 <= mid <= r["end"] + 0.05), None)
        if seg:
            per[seg["label"]][w.get("speaker", "?")] += 1
    main = {k: c.most_common(1)[0][0] for k, c in per.items()}
    owners = defaultdict(list)
    for k, s in main.items():
        owners[s].append(k)
    merged = [sorted(v) for v in owners.values() if len(v) > 1]
    return {"speakers": {k: dict(c) for k, c in per.items()}, "main": main, "merged": merged, "distinct": not merged}


def distinct(pairs: list[str], out: str, project: Path | None = None, language: str = "en") -> dict:
    import transcribe
    table, parts, t = [], [], 0.0
    for pair in pairs:
        if "=" not in pair:
            raise SystemExit(f"use label=path, got {pair!r}")
        label, path = pair.split("=", 1); x = load(path)
        table.append({"label": label, "file": path, "start": round(t, 3), "end": round(t + len(x) / SR, 3)})
        parts += [x, np.zeros(int(0.7 * SR), np.float32)]; t += len(x) / SR + 0.7
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", out],
                   input=np.concatenate(parts).tobytes(), check=True)
    words_path = transcribe.transcribe(out, out=str(Path(out).with_suffix(".scribe.json")), engine="scribe", language=language, project=project)
    res = speaker_map(table, json.load(open(words_path))["words"])
    Path(out).with_suffix(".distinct.json").write_text(json.dumps({"clips": table, **res}, indent=1))
    return res


SAME_TEXT = ["So I checked the list this morning and honestly, I did not expect my name to be on it.",
             "Look, I'm just saying, if there's money sitting out there with my name on it, I want it."]


def distinct_voices(pairs: list[str], out: str, project: Path | None = None, model: str = "eleven_flash_v2_5", language: str = "en") -> dict:
    """Same sentences, same model for every voice, interleaved (A1 B1 C1 ... then the reverse order), then diarization."""
    import voice
    ids = {}
    for pair in pairs:
        if "=" not in pair:
            raise SystemExit(f"use label=VOICE_ID, got {pair!r}")
        label, vid = pair.split("=", 1); ids[label] = vid
    d = Path(out).with_suffix(""); d.mkdir(parents=True, exist_ok=True); clips = []
    for n, text in enumerate(SAME_TEXT):
        for label in (list(ids) if n % 2 == 0 else list(ids)[::-1]):
            f = d / f"{label}-{n + 1}.mp3"
            if not f.exists():
                voice.tts(text, ids[label], f, model, 0.5, 0.75, 0.0, 1.0, project)
            clips.append(f"{label}={f}")
    return distinct(clips, out, project, language)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("view"); v.add_argument("audio", nargs="+"); v.add_argument("--labels", nargs="+"); v.add_argument("--words", nargs="+")
    v.add_argument("--start", type=float, default=0.0); v.add_argument("--end", type=float); v.add_argument("--width", type=int, default=1400); v.add_argument("--out", required=True)
    p = sub.add_parser("profile"); p.add_argument("audio", nargs="+"); p.add_argument("--label")
    dv = sub.add_parser("distinct-voices"); dv.add_argument("voices", nargs="+", help="label=VOICE_ID"); dv.add_argument("--out", required=True)
    dv.add_argument("--project"); dv.add_argument("--model", default="eleven_flash_v2_5"); dv.add_argument("--language", default="en")
    d = sub.add_parser("distinct"); d.add_argument("clips", nargs="+", help="label=path, in speaking order"); d.add_argument("--out", required=True)
    d.add_argument("--project"); d.add_argument("--language", default="en")
    a = ap.parse_args()
    if a.cmd == "view":
        print(view(a.audio, a.labels, a.out, a.start, a.end, a.words, a.width))
    elif a.cmd == "profile":
        print(json.dumps({"label": a.label or Path(a.audio[0]).stem, **profile(a.audio)}, indent=1))
    else:
        from _common import project_dir
        proj = project_dir(a.project) if a.project else None
        r = distinct_voices(a.voices, a.out, proj, a.model, a.language) if a.cmd == "distinct-voices" else distinct(a.clips, a.out, proj, a.language)
        print(json.dumps(r, indent=1))


if __name__ == "__main__":
    main()
