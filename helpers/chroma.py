"""Green screen: key a clip to transparency, or put a keyed presenter over b-roll.

    scripts/taketwo run chroma key <in.mp4> --out cutout.mov [--color 0x00FF00] [--similarity 0.18] [--blend 0.08] [--despill auto|green|blue|none]
    scripts/taketwo run chroma over <cutout.mov> <background.mp4|png> --out composite.mp4 [--scale 0.55] [--anchor bottom-right] [--margin 40]
    scripts/taketwo run chroma sample <in.mp4> [--at 1.0]        # the dominant background colour, to pass as --color

The keyed file is PNG-in-MOV (alpha kept, big but exact). compose.py can also key a segment inline with
{"chroma": {"color": "0x00FF00"}} and place it as a pip layer, which is the usual path; these commands are for
previews and for building a cutout once and reusing it. Despill runs after the key so green fringes go.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ffprobe  # noqa: E402


def sample(src: str, at: float) -> str:
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{at}", "-i", src, "-frames:v", "1", "-vf", "scale=96:-2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
    edge = np.concatenate([a[:96 * 4], a[-96 * 4:]])  # top and bottom rows: background, not the face
    q = np.round(edge / 16).astype(int); keys, counts = np.unique(q, axis=0, return_counts=True)
    c = keys[counts.argmax()] * 16 + 8
    return "0x%02X%02X%02X" % tuple(int(min(255, v)) for v in c)


def key(src: str, out: Path, color: str, similarity: float, blend: float, despill: str = "auto") -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    if despill == "auto":
        despill = "green" if color.upper() in ("0X00FF00", "0X00B140", "0X0FA10F") or "green" in color.lower() else "blue" if "0000FF" in color.upper() or "blue" in color.lower() else "none"
    vf = f"format=rgba,chromakey={color}:{similarity}:{blend}" + (f",despill=type={despill}" if despill != "none" else "")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-vf", vf, "-c:v", "png", "-c:a", "copy", str(out)], check=True)
    return out


def over(cutout: str, background: str, out: Path, scale: float, anchor: str, margin: int) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    bg_is_image = Path(background).suffix.lower() in (".png", ".jpg", ".jpeg")
    dur = ffprobe(cutout)["duration"]
    pos = {"bottom-right": f"W-w-{margin}:H-h-{margin}", "bottom-left": f"{margin}:H-h-{margin}", "top-right": f"W-w-{margin}:{margin}", "top-left": f"{margin}:{margin}", "centre": "(W-w)/2:(H-h)/2", "bottom-centre": f"(W-w)/2:H-h-{margin}"}[anchor]
    bg_in = ["-loop", "1", "-t", f"{dur:.3f}", "-i", background] if bg_is_image else ["-i", background]
    fc = f"[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30[bg];[1:v]scale=iw*{scale}:-2[fg];[bg][fg]overlay={pos}:shortest=1[v]"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *bg_in, "-i", cutout, "-filter_complex", fc, "-map", "[v]", "-map", "1:a?", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(out)], check=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    k = sub.add_parser("key"); k.add_argument("src"); k.add_argument("--out", required=True); k.add_argument("--color", default="0x00FF00"); k.add_argument("--similarity", type=float, default=0.18); k.add_argument("--blend", type=float, default=0.08); k.add_argument("--despill", default="auto", choices=["auto", "green", "blue", "none"])
    o = sub.add_parser("over"); o.add_argument("cutout"); o.add_argument("background"); o.add_argument("--out", required=True); o.add_argument("--scale", type=float, default=0.55); o.add_argument("--anchor", default="bottom-right"); o.add_argument("--margin", type=int, default=40)
    s = sub.add_parser("sample"); s.add_argument("src"); s.add_argument("--at", type=float, default=1.0)
    a = ap.parse_args()
    if a.cmd == "key":
        print(key(a.src, Path(a.out), a.color, a.similarity, a.blend, a.despill))
    elif a.cmd == "over":
        print(over(a.cutout, a.background, Path(a.out), a.scale, a.anchor, a.margin))
    else:
        print(json.dumps({"color": sample(a.src, a.at)}))


if __name__ == "__main__":
    main()
