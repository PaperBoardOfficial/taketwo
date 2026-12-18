"""Find shudder in an export: frame-to-frame motion measured by phase correlation.

    scripts/taketwo run motion out/final.mp4 --edl edit.json            # every segment of the spine
    scripts/taketwo run motion out/final.mp4 --window 4.6:14.4 --window 60:68 [--patch 250,740]

A smooth push or pan moves a patch by a steady, slowly changing amount each frame. Shudder shows as an uneven step size
(step jitter: robust spread, 1.4826 x MAD, of the frame-to-frame change in shift, px) and as direction reversals. One-off
jumps (a caption word appearing, a cut inside the window) do not move a median; repeated whole-pixel steps do. Measured causes (2026-10-14,
three news-style ads): ffmpeg zoompan and whole-pixel paste/resize of moving stills or cards (0.3-8 px steps), handheld or
tape wobble enlarged by a crop (0.5-10 px), and a short looping grain pattern. Fixes: one float affine resample per frame
(PIL transform / box resize, not integer paste), stabilize the source before enlarging it, fresh grain every frame.

Patches are picked automatically on the most textured areas of each interval (grain is blurred out first). A patch on a
moving subject (a speaker, a scrolling screen, a layer still sliding in) also reports "check": pass --patch x,y on a
fixed object (desk, podium, wall) to separate camera shudder from content motion. Evidence, not a verdict on taste.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import TaketwoError, ffprobe  # noqa: E402

JITTER_PX = 0.25        # step jitter above this reads as vibration on a 720x1280 export; smooth sub-pixel pushes measure 0.01-0.1


def _cv2():
    try:
        import cv2
        return cv2
    except ImportError as exc:  # pragma: no cover
        raise TaketwoError("motion checks need opencv-python-headless: run them through scripts/taketwo with uv, or install it into the Python that runs Taketwo") from exc


def frames(video: str, t0: float, t1: float, w: int, h: int) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", video, "-t", f"{t1 - t0:.3f}", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def textured_patches(f0: np.ndarray, size: int, n: int = 3) -> list[tuple[int, int]]:
    cv2 = _cv2(); h, w = f0.shape
    lap = np.abs(cv2.Laplacian(f0, cv2.CV_32F))
    cands = sorted(((float(lap[y:y + size, x:x + size].mean()), x, y)
                    for y in range(0, h - size + 1, max(1, size // 2)) for x in range(0, w - size + 1, max(1, size // 2))), reverse=True)
    out: list[tuple[float, int, int]] = []
    for e, x, y in cands:
        if e < 0.25:
            break
        if all(abs(x - a) >= size or abs(y - b) >= size for _, a, b in out):
            out.append((e, x, y))
        if len(out) == n:
            break
    return [(x, y) for _, x, y in out]


def measure(video: str, t0: float, t1: float, patches: list[tuple[int, int]] | None = None, size: int | None = None) -> dict:
    cv2 = _cv2(); info = ffprobe(Path(video)); w, h = info["width"], info["height"]
    size = size or max(64, min(w, h) // 4)
    f = frames(video, t0, t1, w, h)
    if len(f) < 4:
        return {"start": t0, "end": t1, "verdict": "too short"}
    f = np.stack([cv2.GaussianBlur(x, (0, 0), 1.6) for x in f])
    patches = patches or textured_patches(f[0], size)
    if not patches:
        return {"start": t0, "end": t1, "verdict": "no texture", "note": "flat picture: nothing to measure"}
    win = cv2.createHanningWindow((size, size), cv2.CV_32F)
    worst = None
    for (x, y) in patches:
        x = min(max(0, x), w - size); y = min(max(0, y), h - size)
        d = np.array([cv2.phaseCorrelate(f[i][y:y + size, x:x + size], f[i + 1][y:y + size, x:x + size], win)[0] for i in range(len(f) - 1)])
        for k, axis in ((0, "x"), (1, "y")):
            v = d[:, k]; big = np.abs(v) > 0.08
            rev = int(np.sum((np.sign(v[1:]) != np.sign(v[:-1])) & big[1:] & big[:-1]))
            dv = np.diff(v)
            jit = float(1.4826 * np.median(np.abs(dv - np.median(dv))))   # robust: a word or card appearing is one jump, shudder repeats
            cand = {"patch": [int(x), int(y), size], "axis": axis, "step_jitter_px": round(jit, 3), "reversals": rev,
                    "mean_step_px": round(float(np.mean(v)), 3)}
            if worst is None or (jit, rev) > (worst["step_jitter_px"], worst["reversals"]):
                worst = cand
    verdict = "check" if worst["step_jitter_px"] > JITTER_PX else "smooth"
    return {"start": round(t0, 3), "end": round(t1, 3), "verdict": verdict, **worst}


def edl_windows(edl_path: Path, trim: float) -> list[tuple[str, float, float]]:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from compose import seg_duration
    edl = json.loads(edl_path.read_text()); base = edl_path.resolve().parent; t = 0.0; out = []
    for i, s in enumerate(edl.get("segments") or []):
        d = seg_duration(s, base)
        if i:
            t -= float((s.get("transition") or {}).get("seconds", 0))
        out.append((f"segments[{i}] {Path(s['src']).name}", t + trim, t + d - trim)); t += d
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--edl"); ap.add_argument("--window", action="append", default=[], help="START:END seconds")
    ap.add_argument("--patch", action="append", default=[], help="x,y of a fixed object (top-left of the measured square)")
    ap.add_argument("--size", type=int); ap.add_argument("--trim", type=float, default=0.35, help="seconds skipped at each cut")
    a = ap.parse_args(argv)
    wins = [(f"window {w}", float(w.split(":")[0]), float(w.split(":")[1])) for w in a.window]
    if a.edl:
        wins += edl_windows(Path(a.edl), a.trim)
    if not wins:
        dur = ffprobe(Path(a.video))["duration"]; wins = [("whole video", 0.0, dur)]
    patches = [tuple(int(v) for v in p.split(",")) for p in a.patch] or None
    rows = []
    for name, t0, t1 in wins:
        if t1 - t0 < 0.4:
            continue
        r = {"name": name, **measure(a.video, t0, t1, patches, a.size)}; rows.append(r)
    flagged = [r for r in rows if r["verdict"] == "check"]
    print(json.dumps({"video": a.video, "threshold_px": JITTER_PX, "flagged": len(flagged), "intervals": rows}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
