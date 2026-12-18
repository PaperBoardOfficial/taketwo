"""Local image inspection and explicit look adjustment. Generation uses provider.py.
    scripts/taketwo run image frame video.mp4 1.2 frame.png
    scripts/taketwo run image sheet a.png b.png -o comparison.png
    scripts/taketwo run image light frame.png
    scripts/taketwo run image match-light input.png reference.png output.png
"""
from pathlib import Path
import argparse
import json
import numpy as np
from PIL import Image
def frame(video: str, t: float, out: Path) -> Path:
    import subprocess
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", str(out)], check=True)
    return out



def light(path: str) -> dict:
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]) / 255
    mx = a.max(2); mn = a.min(2); sat = np.where(mx > 0, (mx - mn) / (mx + 1e-6), 0)
    return {"p10": round(float(np.percentile(lum, 10)), 3), "p50": round(float(np.percentile(lum, 50)), 3), "p90": round(float(np.percentile(lum, 90)), 3), "mean": round(float(lum.mean()), 3), "saturation": round(float(sat.mean()), 3)}



def match_light(src: str, ref: str, dst: str) -> dict:
    """Piecewise-linear luminance curve through (p10, p50, p90) of src -> ref, applied to all three channels; colour kept."""
    s, r = light(src), light(ref)
    a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32) / 255
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    xs = [0.0, s["p10"], s["p50"], s["p90"], 1.0]; ys = [0.0, r["p10"], r["p50"], r["p90"], 1.0]
    new = np.interp(lum, xs, ys)
    gain = np.where(lum > 1e-3, new / np.maximum(lum, 1e-3), 1.0)[..., None]
    out = np.clip(a * gain, 0, 1)
    Image.fromarray((out * 255).astype(np.uint8)).save(dst)
    return {"before": s, "reference": r, "after": light(dst)}



def sheet(paths: list[str], out: str, height: int = 640) -> str:
    ims = [Image.open(p).convert("RGB") for p in paths]
    ims = [im.resize((int(im.width * height / im.height), height)) for im in ims]
    canvas = Image.new("RGB", (sum(im.width for im in ims) + 8 * (len(ims) - 1), height), "white"); x = 0
    for im in ims:
        canvas.paste(im, (x, 0)); x += im.width + 8
    canvas.save(out); return out


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("frame");p.add_argument("src");p.add_argument("seconds",type=float);p.add_argument("out")
    p=sub.add_parser("sheet");p.add_argument("paths",nargs="+");p.add_argument("--out","-o",required=True)
    p=sub.add_parser("light");p.add_argument("src")
    p=sub.add_parser("match-light");p.add_argument("src");p.add_argument("ref");p.add_argument("out")
    a=ap.parse_args()
    if a.cmd=="frame":result=frame(a.src,a.seconds,Path(a.out))
    elif a.cmd=="sheet":result=sheet(a.paths,a.out)
    elif a.cmd=="light":result=light(a.src)
    elif a.cmd=="match-light":result=match_light(a.src,a.ref,a.out)
    print(json.dumps(result) if isinstance(result,dict) else result)
