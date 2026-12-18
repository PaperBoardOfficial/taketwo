"""Small shared I/O: environment, media probing, budgets and project-local ledgers."""
from __future__ import annotations
import datetime as _dt
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import uuid
import fcntl
from contextlib import contextmanager
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = Path(os.environ.get("TAKETWO_HOME") or Path.home() / ".taketwo").expanduser().absolute()
# Logical 1080x1920 coordinates used by the compositor, scaled to its actual canvas.
SAFE_TOP, SAFE_BOTTOM = 270, 1450


@contextmanager
def ledger_lock(project: Path):
    with open(project / '.spend.lock', 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def records(project: Path) -> list[dict]:
    path = project / 'spend.jsonl'
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def spent(project: Path, unit: str = 'credits', provider: str | None = None) -> float:
    return sum(float(r['amount']) for r in records(project)
               if r['unit'] == unit and (provider is None or r['provider'] == provider))


def budget_gate(project: Path, cost: float, force: bool = False, unit: str = 'credits', provider: str = 'kie') -> None:
    """Zero means no spend. Null explicitly records uncapped authorization for that currency.

    budget.json records existing user authorization; creating it is not permission.
    Credits are provider-specific. No force flag can bypass an exhausted cap.
    """
    if not math.isfinite(cost) or cost < 0:
        raise TaketwoError('cost must be finite and nonnegative')
    path = project / 'budget.json'
    key = 'usd' if unit == 'usd' else f'{provider}_credits'
    limits = json.loads(path.read_text()) if path.exists() else {}
    limit = limits.get(key, 0)
    if limit is None:
        return
    if isinstance(limit, bool) or not isinstance(limit, (int, float)) or not math.isfinite(limit) or limit < 0:
        raise TaketwoError(f'{path}: {key} must be a nonnegative number or null')
    used = spent(project, unit, None if unit == 'usd' else provider)
    if used + cost > limit:
        raise TaketwoError(f'{key}: {used:g} recorded + {cost:g} requested exceeds {limit:g}; record the user-authorized limit in {path}')


def spend(project: Path, provider: str, kind: str, amount: float, unit: str, note: str = '', event_id: str | None = None) -> None:
    if not math.isfinite(amount):
        raise TaketwoError('spend must be finite')
    # Call under ledger_lock when coupled to a budget reservation or settlement.
    if event_id and any(r.get('event_id') == event_id for r in records(project)):
        return
    row = dict(at=now(), provider=provider, kind=kind, amount=round(amount, 6), unit=unit, note=note)
    if event_id:
        row['event_id'] = event_id
    with open(project / 'spend.jsonl', 'a') as f:
        f.write(json.dumps(row) + '\n')
        f.flush()
        os.fsync(f.fileno())


MAX_720P_PIXELS = 1280 * 720 * 1.01


def within_720p(w: float, h: float) -> bool:
    """720p in any shape: the 1280x720 pixel count. Seedance 2.5's other 720p sizes (1112x834 at 4:3,
    960x960 at 1:1, 1470x630 at 21:9) are within 1% of it, so a side over 720 is not above 720p."""
    return math.isfinite(w) and math.isfinite(h) and w > 0 and h > 0 and w * h <= MAX_720P_PIXELS


def check_res_fields(value, allow_image_1k: bool = False) -> None:
    """Cap output at 720p, allowing a named 1K image tier before local downsampling."""
    if isinstance(value, dict):
        for key, v in value.items():
            if key.lower() in ('resolution', 'output_resolution', 'size') and isinstance(v, (str, int)):
                s = str(v).lower().strip()
                if allow_image_1k and s == '1k':
                    continue
                if s in {'1080p', '1440p', '2160p', '1k', '2k', '4k', '8k', 'fhd', 'uhd'}:
                    raise TaketwoError(f'{key}={v}: output must not exceed 720p')
                pair = re.fullmatch(r'(\d+)\s*[x*]\s*(\d+)', s)
                single = re.fullmatch(r'(\d+)p?', s)
                if pair and not within_720p(*map(int, pair.groups())):
                    raise TaketwoError(f'{key}={v}: output must not exceed 720p (1280x720 pixels in any shape)')
                if single and int(single[1]) > 720:
                    raise TaketwoError(f'{key}={v}: output must not exceed 720p')
            check_res_fields(v, allow_image_1k=allow_image_1k)
        if 'width' in value and 'height' in value:
            w, h = float(value['width']), float(value['height'])
            if not within_720p(w, h):
                raise TaketwoError('output dimensions must not exceed 720p (1280x720 pixels in any shape)')
    elif isinstance(value, list):
        for v in value:
            check_res_fields(v, allow_image_1k=allow_image_1k)
def env_files() -> list[Path]:
    """Credential files in priority order: a checkout's own .env, then ~/.taketwo/.env for installed copies."""
    return [ROOT / ".env", STATE_DIR / ".env"]


def load_env() -> None:
    """Fill unset variables from env_files(); a variable already in the environment always wins."""
    for p in env_files():
        if not p.exists():
            continue
        for line in p.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            v = v.split("  #")[0].strip().strip('"').strip("'")
            if k.strip() and v and not os.environ.get(k.strip()):
                os.environ[k.strip()] = v


def workspace() -> Path:
    """The folder whose projects/ receives new projects. TAKETWO_WORKSPACE when set; the checkout itself when run
    inside a git checkout of Taketwo; the folder above projects/ when run inside a project; else the current folder.
    Never an installed copy of Taketwo, such as a plugin or a copied skill."""
    if os.environ.get("TAKETWO_WORKSPACE"):
        return Path(os.environ["TAKETWO_WORKSPACE"]).expanduser().resolve()
    cwd = Path.cwd().resolve()
    if cwd == ROOT or ROOT in cwd.parents:
        if (ROOT / ".git").exists():
            return ROOT
        raise TaketwoError(f"{ROOT} is an installed copy of Taketwo; run from your own working folder or set TAKETWO_WORKSPACE")
    for p in (cwd, *cwd.parents):
        if p.parent.name == "projects" and (p / "project.md").is_file():
            return p.parent.parent
    return cwd



class TaketwoError(RuntimeError):
    """A refusal or a missing requirement, raised (never sys.exit) so a composed `taketwo py` script keeps control."""



def env(name: str, required: bool = True) -> str:
    load_env()
    v = os.environ.get(name, "")
    if required and not v:
        raise TaketwoError(f"{name} is not set: export it, or add it to ~/.taketwo/.env or the Taketwo folder's .env (see .env.example)")
    return v



def run(cmd: list[str], timeout: int = 900, check: bool = True, quiet: bool = True) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode != 0:
        raise RuntimeError(f"{cmd[0]} exited {r.returncode}: {(r.stderr or r.stdout)[-800:]}")
    if not quiet and r.stderr:
        print(r.stderr[-400:], file=sys.stderr)
    return r.stdout



def ffprobe(path: str | Path) -> dict:
    out = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate,sample_rate,duration,codec_name,pix_fmt:format=duration,size", "-of", "json", str(path)])
    j = json.loads(out)
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), None)
    fps = 0.0
    if v and v.get("avg_frame_rate") and "/" in v["avg_frame_rate"]:
        n, d = v["avg_frame_rate"].split("/")
        fps = round(int(n) / int(d), 2) if int(d) else 0.0
    return {"width": int(v["width"]) if v else 0, "height": int(v["height"]) if v else 0, "fps": fps, "duration": float(j.get("format", {}).get("duration") or 0),
            "video_duration": float(v.get("duration") or j.get("format", {}).get("duration") or 0) if v else 0,
            "video_codec": v.get("codec_name") if v else None, "pixel_format": v.get("pix_fmt") if v else None,
            "audio_codec": a.get("codec_name") if a else None, "sample_rate": int(a.get("sample_rate") or 0) if a else 0,
            "has_audio": a is not None, "bytes": int(j.get("format", {}).get("size") or 0)}



def duration_of(path: str | Path) -> float:
    return ffprobe(path)["duration"]



def sha1(path: str | Path) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()



def download(url: str, dest: str | Path, timeout: int = 300) -> Path:
    dest = Path(dest); dest.parent.mkdir(parents=True, exist_ok=True)
    # Wikimedia and some CDNs refuse requests without a descriptive User-Agent (403 on 2026-09-16 with the default one)
    with requests.get(url, stream=True, timeout=timeout, headers={"User-Agent": "taketwo/0.1 (video-ad harness; contact the operator via the repo)"}) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(1 << 16):
                f.write(chunk)
    return dest



def now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")



def project_dir(explicit: str | None = None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    load_env()
    if os.environ.get("TAKETWO_PROJECT"):
        return Path(os.environ["TAKETWO_PROJECT"]).resolve()
    return Path.cwd().resolve()



def read_brief(project: Path) -> dict:
    """The key: value lines at the top of brief.md, plus everything under '## What I want' as text."""
    p = project / "brief.md"
    out: dict = {}
    if not p.exists():
        return out
    text = p.read_text()
    for line in text.splitlines():
        m = re.match(r"^([a-z_]+):\s*(.*?)\s*(?:\s#.*)?$", line)  # a comment needs a space before its #, so "#FFD60A" survives
        if m and not line.startswith(" "):
            out[m.group(1)] = m.group(2).strip()
    m = re.search(r"## What I want\s*\n(.*)", text, re.S)
    out["ask"] = m.group(1).strip() if m else ""
    return out



def upload(path: str | Path, content_type: str | None = None, prefix: str = "taketwo") -> str:
    """Upload a local file to the configured public bucket (Supabase Storage, any project) and return its public URL.
    Configure UPLOAD_SUPABASE_URL, UPLOAD_SUPABASE_KEY (service role) and UPLOAD_BUCKET (a public bucket)."""
    path = Path(path)
    ct = content_type or {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".mp4": "video/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".webm": "video/webm"}.get(path.suffix.lower(), "application/octet-stream")
    url = env("UPLOAD_SUPABASE_URL").rstrip("/"); key = env("UPLOAD_SUPABASE_KEY"); bucket = env("UPLOAD_BUCKET")
    name = f"{prefix}/{int(_dt.datetime.now().timestamp())}-{uuid.uuid4().hex[:8]}{path.suffix.lower()}"
    r = requests.post(f"{url}/storage/v1/object/{bucket}/{name}", headers={"Authorization": f"Bearer {key}", "apikey": key, "Content-Type": ct, "x-upsert": "false"}, data=path.read_bytes(), timeout=300)
    if r.status_code >= 300:
        raise RuntimeError(f"upload failed {r.status_code}: {r.text[:200]}")
    return f"{url}/storage/v1/object/public/{bucket}/{name}"

