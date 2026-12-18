"""Get source material: the ad to clone, real footage, real photos, any file.

    scripts/taketwo run fetch ad <meta ad library url or id> [--out source/] [--index 0]   # video + copy + page via ScrapeCreators
    scripts/taketwo run fetch pinterest "<person and capture context>" --out refs/people --project . --prepare
    scripts/taketwo run fetch pinterest "<same query>" --out refs/people --project . [--mcp-result result.json] [-n 12] [--cursor ...]
    scripts/taketwo run fetch youtube search "<query>" [-n 8] [--min 60]          # real videos: id, title, seconds, url
    scripts/taketwo run fetch youtube slice <url or id> --start 420 --seconds 14 --out broll/walk.mp4 [--with-audio]
    scripts/taketwo run fetch wikimedia "<query>" [-n 8]                          # real high-res place photos (curl-friendly API)
    scripts/taketwo run fetch url <https://...> --out file

Pinterest search runs in the agent's ScrapeCreators MCP. Prepare once, call the returned tool/arguments,
then import its saved result; see tools.md for the result envelope. Without --mcp-result, reuse a completed
search. Preparation reserves credit but never calls MCP. Pinterest does not use a local API key.
YouTube MCP can discover candidates; this helper downloads selected slices. Some datacenter downloads need
cookies (YT_COOKIES_FILE or ~/.yt-cookies.txt); local downloads also worked without a new cookie export.
Slices are video-only 720p by default; --with-audio keeps the sound. Choose footage for the specific action,
detail or proof the script needs. A wide real vlog can help with camera/environment motion; a close-up may
be the right product demonstration. Inspect the actual slice and retain its source/usable rights.
Pexels and Pixabay may block requests or browser automation; use an accessible source or existing media.
"""
from __future__ import annotations

import argparse
import json
import hashlib
import math
import os
import re
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import TaketwoError, download, env, load_env, budget_gate, ledger_lock, now, project_dir, sha1, spend  # noqa: E402

SC_AD = "https://api.scrapecreators.com/v1/facebook/adLibrary/ad"
SC_PINTEREST_TOOL = "mcp__scrapecreators__v1_pinterest_search"


def _save_json(path: Path, value: dict) -> None:
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, indent=2) + '\n')
    os.replace(temp, path)


def _pinterest_request(query: str, cursor: str | None) -> dict:
    query = query.strip()
    if not query:
        raise TaketwoError('Pinterest needs a nonempty query')
    request = {'query': query}
    if cursor:
        request['cursor'] = cursor
    return request


def _pinterest_receipt(receipt: Path, request: dict) -> dict:
    record = json.loads(receipt.read_text())
    if record.get('request') != request:
        raise TaketwoError('this folder contains another search; use a different output folder')
    return record


def prepare_pinterest_search(query: str, out: Path, project: Path, cursor: str | None = None) -> dict:
    """Reserve one page before the agent calls MCP; only the first preparation permits a call."""
    request = _pinterest_request(query, cursor)
    receipt = out / 'search.json'
    with ledger_lock(project):
        if receipt.exists():
            record = _pinterest_receipt(receipt, request)
            if record.get('state') != 'complete':
                raise TaketwoError('previous search is pending or uncertain; recover its MCP result, do not call again')
            return {'call_mcp': False, 'state': 'complete', 'receipt': str(receipt)}
        budget_gate(project, 1, provider='scrapecreators')
        out.mkdir(parents=True, exist_ok=True)
        record = {'request': request, 'state': 'requested', 'at': now(), 'tool': SC_PINTEREST_TOOL,
                  'project': str(project.resolve()), 'request_id': secrets.token_hex(12)}
        _save_json(receipt, record)
        spend(project, 'scrapecreators', 'pinterest search', 1, 'credits',
              'reserved estimate; ' + str(receipt), record['request_id'] + ':reserve')
    return {'call_mcp': True, 'tool': SC_PINTEREST_TOOL, 'arguments': request,
            'request_id': record['request_id'], 'receipt': str(receipt)}


def _pinterest_result(result: dict) -> dict:
    """Accept native MCP structured content, JSON text content, or its decoded provider body."""
    if not isinstance(result, dict) or result.get('isError'):
        raise TaketwoError('ScrapeCreators MCP returned an error; inspect the saved result')
    data = result.get('structuredContent')
    if data is None:
        data = result if 'pins' in result else None
        for block in result.get('content') or []:
            if data is not None:
                break
            if not isinstance(block, dict) or block.get('type') != 'text':
                continue
            try:
                candidate = json.loads(block.get('text', ''))
            except (ValueError, TypeError):
                continue
            if isinstance(candidate, dict) and ('pins' in candidate or candidate.get('success') is False):
                data = candidate
    if not isinstance(data, dict) or data.get('success') is False or not isinstance(data.get('pins'), list):
        raise TaketwoError('Pinterest MCP result did not contain a successful pins list')
    return data


def pinterest_search(query: str, out: Path, project: Path, cursor: str | None = None,
                     mcp_result: Path | None = None) -> dict:
    """Import the agent's MCP result or reuse a completed page, including old REST receipts."""
    request = _pinterest_request(query, cursor)
    receipt = out / 'search.json'
    with ledger_lock(project):
        if not receipt.exists():
            raise TaketwoError('prepare the Pinterest search with --prepare before calling ScrapeCreators MCP')
        record = _pinterest_receipt(receipt, request)
        if mcp_result is not None:
            if record.get('tool') != SC_PINTEREST_TOOL or record.get('project') != str(project.resolve()):
                raise TaketwoError('MCP result needs a search prepared in this project')
            try:
                envelope = json.loads(mcp_result.read_text())
            except (OSError, ValueError) as exc:
                raise TaketwoError(f'cannot read MCP result file: {mcp_result}') from exc
            if (not isinstance(envelope, dict) or envelope.get('request_id') != record['request_id']
                    or envelope.get('arguments') != request or 'result' not in envelope):
                raise TaketwoError('MCP result must contain the prepared request_id, arguments and result')
            result = envelope['result']
            if 'mcp_result' in record and record['mcp_result'] != result:
                raise TaketwoError('this receipt already contains another MCP result; preserve it')
            if record.get('state') == 'complete':
                return record['response']
            record.update(mcp_result=result, state='uncertain')
            _save_json(receipt, record)
            try:
                data = _pinterest_result(result)
                record['response'] = data
                actual = data.get('credits_charged')
                if isinstance(actual, (int, float)) and not isinstance(actual, bool) and math.isfinite(actual) and actual >= 0:
                    spend(project, 'scrapecreators', 'pinterest search settlement', actual - 1, 'credits',
                          'provider credits_charged; ' + str(receipt), record['request_id'] + ':settle')
                record['state'] = 'complete'
                record.pop('error', None)
                _save_json(receipt, record)
            except Exception as exc:
                record.update(state='uncertain', error=str(exc))
                _save_json(receipt, record)
                raise
        if record.get('state') != 'complete':
            raise TaketwoError('previous search is pending or uncertain; import its saved --mcp-result, do not call again')
    return record['response']


def pinterest_image(pin: dict) -> dict | None:
    """Select the pin's image, never the pinner's profile avatar. Inspect realism separately."""
    candidates = [v for v in (pin.get('images') or {}).values()
                  if isinstance(v, dict) and isinstance(v.get('url'), str) and v['url'].startswith(('https://', 'http://'))]
    def area(v):
        try:
            return float(v.get('width') or 0) * float(v.get('height') or 0)
        except (TypeError, ValueError):
            return 0
    return max(candidates, key=area) if candidates else None


def fetch_pinterest(query: str, out: Path, project: Path, n: int = 12, cursor: str | None = None,
                    mcp_result: Path | None = None) -> dict:
    """Download bounded references and labelled sheets, preserving source provenance.

    Saved files fit 720x1280 without cropping or upscaling. A search returns candidates,
    not verified real people. Re-running the same folder reuses the paid search.
    """
    from PIL import Image, ImageDraw, ImageOps
    if not 1 <= n <= 100:
        raise TaketwoError('choose 1 to 100 candidates from this page')
    data = pinterest_search(query, out, project, cursor, mcp_result)
    manifest = out / 'people.json'
    prior = json.loads(manifest.read_text()) if manifest.exists() else {}
    previous = prior.get('downloads', prior.get('candidates', []))
    known = {r['file']: r for r in previous}
    rows = []; errors = []; seen = set(); hashes = set()
    for pin in data['pins']:
        image = pinterest_image(pin) if isinstance(pin, dict) else None
        if not image or image['url'] in seen:
            continue
        url = image['url']; seen.add(url)
        name = hashlib.sha256(url.encode()).hexdigest()[:16] + '.jpg'
        dst = out / name; temp = out / (name + '.download')
        try:
            if not (dst.is_file() and name in known and sha1(dst) == known[name]['sha1']):
                if dst.exists() and name not in known:
                    raise TaketwoError(f'{dst} is not a managed candidate; preserve it and choose another folder')
                download(url, temp)
                with Image.open(temp) as original:
                    im = ImageOps.exif_transpose(original).convert('RGB')
                    im.thumbnail((720, 1280), Image.Resampling.LANCZOS)
                    im.save(temp, format='JPEG', quality=94)
                os.replace(temp, dst)
            with Image.open(dst) as im:
                width, height = im.size
            digest = sha1(dst)
            if digest in hashes:
                continue
            hashes.add(digest)
            rows.append({'label': len(rows) + 1, 'file': name, 'sha1': digest, 'width': width, 'height': height,
                         'pin_id': pin.get('id'), 'pin_url': pin.get('url'), 'source_url': pin.get('link'),
                         'image_url': url, 'description': pin.get('description') or pin.get('title'),
                         'inspection': 'unreviewed; not authenticated as a real photograph'})
            known[name] = rows[-1]
        except (requests.RequestException, OSError, ValueError, TaketwoError) as exc:
            errors.append({'pin_url': pin.get('url'), 'image_url': url, 'error': str(exc)})
        finally:
            temp.unlink(missing_ok=True)
        if len(rows) >= n:
            break
    sheets = []
    for start in range(0, len(rows), 12):
        batch = rows[start:start+12]
        sheet = Image.new('RGB', (720, math.ceil(len(batch) / 3) * 320), '#202020')
        draw = ImageDraw.Draw(sheet)
        for i, row in enumerate(batch):
            with Image.open(out / row['file']) as im:
                thumb = im.copy(); thumb.thumbnail((232, 286))
            x, y = (i % 3) * 240, (i // 3) * 320
            sheet.paste(thumb, (x + (240 - thumb.width) // 2, y + 4))
            draw.text((x + 8, y + 296), f"{row['label']:02d}  {row['width']}x{row['height']}", fill='white')
        name = f'contact-{start // 12 + 1:02d}.jpg'; sheet.save(out / name, quality=92); sheets.append(name)
    result = {'query': query.strip(), 'cursor': cursor, 'next_cursor': data.get('cursor'),
              'search': 'search.json', 'candidates': rows, 'downloads': list(known.values()), 'sheets': sheets, 'errors': errors}
    _save_json(manifest, result)
    if not rows and errors:
        raise TaketwoError(f'no candidate downloaded; inspect {manifest}. The paid search is cached.')
    return {'candidates': len(rows), 'manifest': str(manifest), 'sheets': [str(out / x) for x in sheets],
            'download_errors': len(errors), 'has_next_page': bool(data.get('cursor'))}


def ytdlp() -> str:
    for c in (os.environ.get("YT_DLP_PATH"), shutil.which("yt-dlp"), str(Path.home() / ".local/bin/yt-dlp"), "/usr/local/bin/yt-dlp"):
        if c and Path(c).exists():
            return c
    raise TaketwoError("yt-dlp not found: install it (pipx install yt-dlp, brew install yt-dlp) or set YT_DLP_PATH")


def cookie_args() -> list[str]:
    load_env()
    for c in (os.environ.get("YT_COOKIES_FILE"), str(Path.home() / ".yt-cookies.txt")):
        if c and Path(c).exists():
            return ["--cookies", c]
    return []


def ad_id(s: str) -> str:
    m = re.search(r"[?&]id=(\d+)", s)
    return m.group(1) if m else re.sub(r"\D", "", s)


def fetch_ad(link: str, out_dir: Path, index: int = 0) -> dict:
    aid = ad_id(link)
    # ScrapeCreators answers inconsistently for the same live ad (2026-09-16: a proxy 402 wrapped in a 500, then an empty
    # snapshot with "the ad doesn't exist", then five clean responses within a minute). Three attempts before refusing.
    for attempt in range(3):
        r = requests.get(SC_AD, params={"id": aid}, headers={"x-api-key": env("SCRAPECREATORS_API_KEY")}, timeout=60)
        j = r.json() if r.content else {}
        if r.status_code < 300 and j.get("snapshot"):
            break
        print(f"Ad Library lookup attempt {attempt + 1}: {j.get('message') or j.get('error') or r.status_code}", file=sys.stderr); time.sleep(4)
    else:
        raise TaketwoError(f"Ad Library lookup failed three times: {j.get('message') or j.get('error') or r.status_code}; the ad may be gone, or the API is having a bad minute")
    s = j["snapshot"]
    vids = list(s.get("videos") or []) + [c for c in (s.get("cards") or []) if c.get("video_hd_url") or c.get("video_sd_url")]
    if len(vids) > 1:
        print(f"this ad carries {len(vids)} videos; downloading index {index} (pass --index to pick another)", file=sys.stderr)
    v = vids[index] if len(vids) > index else None
    url = (v or {}).get("video_hd_url") or (v or {}).get("video_sd_url")
    body = s.get("body"); body = body.get("text") if isinstance(body, dict) else body
    meta = {"id": aid, "url": f"https://www.facebook.com/ads/library/?id={aid}", "pageName": s.get("page_name", ""), "body": body or "", "title": s.get("title", ""), "linkUrl": s.get("link_url", ""),
            "isActive": j.get("isActive"), "videoUrl": url, "videoCount": len(vids), "videoIndex": index, "previewUrl": (v or {}).get("video_preview_image_url")}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "ad.json").write_text(json.dumps(meta, indent=2))
    if url:
        download(url, out_dir / "ad.mp4"); meta["file"] = str(out_dir / "ad.mp4")
    else:
        print("this ad has no video (image ad)", file=sys.stderr)
    return meta


def yt_search(query: str, n: int, min_seconds: int) -> list[dict]:
    out = subprocess.run([ytdlp(), "--js-runtimes", "node", *cookie_args(), "--flat-playlist", "-J", f"ytsearch{n * 2}:{query}"], capture_output=True, text=True, timeout=180).stdout
    j = json.loads(out or "{}")
    rows = []
    for e in j.get("entries") or []:
        d = e.get("duration") or 0
        if d and d < min_seconds:
            continue
        rows.append({"id": e.get("id"), "title": e.get("title"), "seconds": d, "url": e.get("url") or f"https://www.youtube.com/watch?v={e.get('id')}", "channel": e.get("channel") or e.get("uploader")})
    return rows[:n]


def yt_slice(url: str, start: float, seconds: float, out: Path, with_audio: bool) -> Path:
    if not url.startswith("http"):
        url = f"https://www.youtube.com/watch?v={url}"
    out.parent.mkdir(parents=True, exist_ok=True); raw = out.with_suffix(".raw.mp4")
    fmt = "bv*[height<=720][ext=mp4]+ba[ext=m4a]/b[height<=720]" if with_audio else "bv*[height<=720][ext=mp4]/bv*[height<=720]/b[height<=720]"
    cmd = [ytdlp(), "--js-runtimes", "node", *cookie_args(), "--no-playlist", "--download-sections", f"*{start}-{start + seconds + 2}", "-f", fmt, "--force-keyframes-at-cuts", "-o", str(raw), url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0 or not raw.exists():
        raise TaketwoError(f"yt-dlp failed: {(r.stderr or r.stdout)[-400:]}")
    a = [] if with_audio else ["-an"]
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(raw), "-t", f"{seconds}", *a, "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", *(["-c:a", "aac"] if with_audio else []), str(out)], check=True)
    raw.unlink(missing_ok=True)
    return out


def wikimedia(query: str, n: int) -> list[dict]:
    r = requests.get("https://commons.wikimedia.org/w/api.php", params={"action": "query", "generator": "search", "gsrsearch": query, "gsrnamespace": 6, "gsrlimit": n, "prop": "imageinfo", "iiprop": "url|size|mime", "format": "json"},
                     headers={"User-Agent": "taketwo/0.1 (video ad research)"}, timeout=60)
    pages = (r.json().get("query") or {}).get("pages") or {}
    rows = []
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime", "").startswith("image/"):
            rows.append({"title": p.get("title"), "url": ii.get("url"), "width": ii.get("width"), "height": ii.get("height")})
    return sorted(rows, key=lambda x: -(x.get("width") or 0))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("ad"); a1.add_argument("link"); a1.add_argument("--out", default="source"); a1.add_argument("--index", type=int, default=0, help="which video of a multi-video ad")
    p = sub.add_parser("pinterest"); p.add_argument("query"); p.add_argument("--out", required=True); p.add_argument("--project", required=True); p.add_argument("-n", type=int, default=12); p.add_argument("--cursor")
    pm = p.add_mutually_exclusive_group()
    pm.add_argument("--prepare", action="store_true", help="reserve one search and return the agent's MCP call; no network request")
    pm.add_argument("--mcp-result", type=Path, help="saved MCP result envelope from the prepared call (see tools.md)")
    y = sub.add_parser("youtube"); ys = y.add_subparsers(dest="ycmd", required=True)
    s1 = ys.add_parser("search"); s1.add_argument("query"); s1.add_argument("-n", type=int, default=8); s1.add_argument("--min", type=int, default=60, help="skip videos shorter than this many seconds")
    s2 = ys.add_parser("slice"); s2.add_argument("url"); s2.add_argument("--start", type=float, required=True); s2.add_argument("--seconds", type=float, required=True); s2.add_argument("--out", required=True); s2.add_argument("--with-audio", action="store_true")
    wm = sub.add_parser("wikimedia"); wm.add_argument("query"); wm.add_argument("-n", type=int, default=8)
    u = sub.add_parser("url"); u.add_argument("url"); u.add_argument("--out", required=True)
    a = ap.parse_args()
    try:
        _dispatch(a)
    except (TaketwoError, requests.RequestException) as e:
        sys.exit(f"refused: {e}")


def _dispatch(a) -> None:
    if a.cmd == "ad":
        print(json.dumps(fetch_ad(a.link, Path(a.out), a.index), indent=2))
    elif a.cmd == "pinterest":
        if a.prepare:
            result = prepare_pinterest_search(a.query, Path(a.out), project_dir(a.project), a.cursor)
        else:
            result = fetch_pinterest(a.query, Path(a.out), project_dir(a.project), a.n, a.cursor, a.mcp_result)
        print(json.dumps(result, indent=2))
    elif a.cmd == "youtube" and a.ycmd == "search":
        for r in yt_search(a.query, a.n, a.min):
            print(f"{r['id']}  {r['seconds'] or '?':>5}s  {r['title']}  ({r['channel']})  {r['url']}")
    elif a.cmd == "youtube":
        print(yt_slice(a.url, a.start, a.seconds, Path(a.out), a.with_audio))
    elif a.cmd == "wikimedia":
        for r in wikimedia(a.query, a.n):
            print(f"{r['width']}x{r['height']}  {r['title']}  {r['url']}")
    else:
        print(download(a.url, a.out))


if __name__ == "__main__":
    main()
