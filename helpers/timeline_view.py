"""Filmstrip + waveform + word labels for a time range, one PNG. The visual drill-down for a decision:
an ambiguous pause, a cut point, a lip-sync check, a caption placement.

    scripts/taketwo run timeline_view <video> <start> <end> [-o out.png] [--words words.json] [--n-frames 12]

Do not scan a whole ad with it; use measure.py's contact sheets for that.
"""
from __future__ import annotations

import argparse
import bisect
import json
import subprocess
import tempfile
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from _common import TaketwoError, ffprobe

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def frame_clock(video: str) -> list[float]:
    """Use actual decoded timestamps, not rounded average FPS, for boundary evidence."""
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                        '-show_entries', 'frame=best_effort_timestamp_time', '-of', 'json', video],
                       capture_output=True, text=True)
    if p.returncode:
        raise TaketwoError(f'cannot read export frame timestamps: {p.stderr[-1000:]}')
    try:
        return [float(f['best_effort_timestamp_time']) for f in json.loads(p.stdout)['frames']]
    except (ValueError, KeyError, TypeError) as exc:
        raise TaketwoError(f'export has unusable frame timestamps: {exc}') from exc

def sample_frames(video: str, start: float, end: float, n: int) -> list[tuple[int, float]]:
    clock = frame_clock(video)
    if not clock or any(not math.isfinite(t) for t in clock) or any(b <= a for a, b in zip(clock, clock[1:])):
        raise TaketwoError('timeline needs increasing decoded frame timestamps')
    samples = []
    for i in range(n):
        at = start + (i + .5) * (end - start) / n
        index = bisect.bisect_right(clock, at) - 1
        if index < 0:
            raise TaketwoError(f'no displayed frame at {at:.6f}s')
        samples.append((index, clock[index]))
    return samples


def frames(video: str, start: float, end: float, n: int, td: str, samples=None) -> list[Image.Image]:
    out = []
    # Sample inside the interval: end is an exclusive boundary and may be EOF.
    samples = sample_frames(video, start, end, n) if samples is None else samples
    for i, (index, t) in enumerate(samples):
        p = f"{td}/f{i:03d}.jpg"
        result = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", video, "-frames:v", "1", "-q:v", "4", "-vf", f"select=eq(n\\,{index}),scale=-2:360", p], capture_output=True)
        if result.returncode:
            raise TaketwoError(f'timeline frame extraction failed: {result.stderr.decode(errors="replace")[-1000:]}')
        try:
            out.append(Image.open(p).convert("RGB"))
        except OSError as exc:
            raise TaketwoError(f'timeline has no decoded frame at {t:.6f}s') from exc
    return out


def envelope(video: str, start: float, end: float, samples: int) -> np.ndarray:
    if not ffprobe(video)['has_audio']:
        return np.zeros(samples)
    result = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{start:.3f}", "-i", video, "-t", f"{end - start:.3f}", "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True)
    if result.returncode:
        raise TaketwoError(f'timeline audio extraction failed: {result.stderr.decode(errors="replace")[-1000:]}')
    raw = result.stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if x.size == 0:
        return np.zeros(samples)
    win = max(1, x.size // samples); usable = (x.size // win) * win
    env = np.sqrt((x[:usable].reshape(-1, win) ** 2).mean(axis=1))
    env = np.pad(env, (0, max(0, samples - env.size)))[:samples]
    return env / env.max() if env.max() > 0 else env


def render(video: str, start: float, end: float, out: str, words_path: str | None, n_frames: int) -> str:
    info = ffprobe(video)
    if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < end <= info['video_duration'] and n_frames > 0):
        raise TaketwoError('timeline requires 0 <= start < end <= video duration and positive frame count')
    samples = sample_frames(video, start, end, n_frames)
    with tempfile.TemporaryDirectory() as td:
        fr = frames(video, start, end, n_frames, td, samples)
    strip_w = sum(f.width for f in fr) + 4 * (len(fr) - 1); strip_h = fr[0].height
    wave_h = 150; label_h = 70; W = max(strip_w, 900); H = strip_h + wave_h + label_h + 30
    im = Image.new("RGB", (W, H), (18, 18, 18)); d = ImageDraw.Draw(im)
    x = 0
    try:
        small = ImageFont.truetype(FONT, 14); mid = ImageFont.truetype(FONT, 16)
    except OSError:  # the DejaVu path is Linux-only; labels are evidence, not style
        small = mid = ImageFont.load_default()
    times = [at for _, at in samples]
    for i, f in enumerate(fr):
        im.paste(f, (x, 0)); t = times[i]
        d.rectangle([x, 0, x + 60, 18], fill=(0, 0, 0)); d.text((x + 4, 2), f"{t:.2f}s", font=small, fill=(255, 255, 255)); x += f.width + 4
    env = envelope(video, start, end, strip_w); y0 = strip_h + 10
    px = np.arange(strip_w) * (W / max(1, strip_w))
    for i in range(strip_w):
        h = int(env[i] * (wave_h - 10)); d.line([(px[i], y0 + wave_h - h), (px[i], y0 + wave_h)], fill=(90, 200, 120) if env[i] > 0.06 else (70, 70, 70))
    words = []
    if words_path:
        j = json.load(open(words_path)); ws = j["words"] if isinstance(j, dict) else j
        words = [w for w in ws if w.get("type", "word") == "word" and w["end"] > start and w["start"] < end]
    ly = y0 + wave_h + 8; row = 0; last_x = -1e9
    for w in words:
        xx = (w["start"] - start) / (end - start) * W
        row = 0 if xx - last_x > 70 else (row + 1) % 3
        d.line([(xx, y0), (xx, y0 + wave_h)], fill=(255, 210, 60), width=1)
        d.text((xx + 2, ly + row * 20), w["text"], font=mid, fill=(255, 230, 120)); last_x = xx
    for i in range(len(words) - 1):
        gap = words[i + 1]["start"] - words[i]["end"]
        if gap >= 0.3:
            a = (words[i]["end"] - start) / (end - start) * W; b = (words[i + 1]["start"] - start) / (end - start) * W
            d.rectangle([a, y0, b, y0 + wave_h], outline=(200, 80, 80)); d.text((a + 3, y0 + 3), f"gap {gap:.2f}s", font=small, fill=(240, 120, 120))
    d.text((6, H - 20), f"{Path(video).name}  {start:.2f} to {end:.2f} s  ({len(fr)} frames, relative waveform, {len(words)} words)", font=small, fill=(180, 180, 180))
    im.save(out); return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("start", type=float); ap.add_argument("end", type=float); ap.add_argument("-o", "--out"); ap.add_argument("--words"); ap.add_argument("--n-frames", type=int, default=12)
    a = ap.parse_args()
    out = a.out or f"timeline_{a.start:.1f}_{a.end:.1f}.png"
    print(render(a.video, a.start, a.end, out, a.words, a.n_frames))


if __name__ == "__main__":
    main()
