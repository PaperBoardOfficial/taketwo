"""Exact provider requests with one submission and a recoverable local receipt.

    provider.py kie submit request.json --speech pilot --receipt tasks/take.json --estimate 100 --out take.mp4 --project .
    provider.py hf submit request.json --speech reviewed --performance check/read.json --receipt tasks/take.json --estimate 100 --out take.mp4 --project .
    provider.py record-performance read.wav --direction direction.md --findings listening.md --reviewer NAME --verdict accepted --out check/read.json
    provider.py waive-listening --by NAME --quote "their words" --out check/listening-waiver.json
    provider.py status tasks/take.json
    provider.py upload local.png
    provider.py hf login|tools|models [query]

Kie request: {"model": "exact/current/id", "input": {...}}.
Higgsfield request: {"tool": "generate_video", "arguments": {...}}; use its schema.
Set the provider's output resolution explicitly using its documented fields.
For stills, --out frame.png (or .jpg/.jpeg/.webp) permits a required native 1K tier;
status cleanly downsamples the download to fit 720x1280 (1280x720 landscape),
without cropping or upscaling. Video requests retain the 720p cap. Prefer PNG for
working stills. The provider request itself is never silently resized or rewritten.
Submit returns immediately; status polls existing IDs once and downloads finished
outputs. An uncertain submission is NEVER resubmitted by status. Receipts may
contain signed media URLs: keep them in ignored projects, never in skills.
New video/unspecified-output requests declare --speech none|pilot|reviewed|waived.
Reviewed speech needs a listening record tied to unchanged media, direction and
findings. This records a reviewer's assertion; it cannot hear or grade acting.
Waived speech needs a record of who chose to judge speech on the finished video
instead of a pilot, in their words; it records that choice, not a listening.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import secrets
import sys
import urllib.parse
import requests
from _common import (TaketwoError, budget_gate, check_res_fields, download, env,
                     ffprobe, ledger_lock, now, project_dir, sha1, spend, upload, within_720p)
from script import resolve_bindings

KIE = 'https://api.kie.ai'
IMAGE_SUFFIXES = {'.png', '.jpg', '.jpeg', '.webp'}


def save(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + '.' + secrets.token_hex(4) + '.tmp')
    tmp.write_text(json.dumps(record, indent=2) + '\n')
    os.replace(tmp, path)


def _review_file(path: Path) -> dict:
    path = path.resolve()
    if not path.is_file() or not path.stat().st_size:
        raise TaketwoError(f'performance review file is missing or empty: {path}')
    return {'path': str(path), 'sha1': sha1(path)}


def record_performance(media: Path, direction: Path, findings: Path,
                       reviewer: str, verdict: str) -> dict:
    """Freeze an actual listening review, not an ASR or waveform-generated pass."""
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise TaketwoError('name the reviewer who listened')
    if verdict not in ('accepted', 'rejected'):
        raise TaketwoError('performance verdict must be accepted or rejected')
    files = {k: _review_file(p) for k, p in
             [('media', media), ('direction', direction), ('findings', findings)]}
    info = ffprobe(media)
    if not info['has_audio'] or info['duration'] <= 0:
        raise TaketwoError('performance review needs playable audio or a video with audio')
    for name in ('direction', 'findings'):
        if not Path(files[name]['path']).read_text().strip():
            raise TaketwoError(f'performance {name} must contain review context')
    return {'version': 1, 'method': 'listening', 'reviewer': reviewer.strip(),
            'verdict': verdict, 'created': now(), 'files': files}


def check_performance(path: Path) -> dict:
    """Reject missing, rejected or stale evidence before reserving paid work."""
    try:
        record = json.loads(path.read_text())
        if not isinstance(record, dict) or record.get('version') != 1 or record.get('method') != 'listening':
            raise TaketwoError('performance evidence must be a listening record')
        if record.get('verdict') != 'accepted':
            raise TaketwoError('performance has not been accepted after listening')
        if not isinstance(record.get('reviewer'), str) or not record['reviewer'].strip():
            raise TaketwoError('performance record must name who listened')
        files = record.get('files')
        if not isinstance(files, dict) or set(files) != {'media', 'direction', 'findings'}:
            raise TaketwoError('performance record needs media, direction and findings')
        for name, entry in files.items():
            if not isinstance(entry, dict) or not isinstance(entry.get('path'), str) or not Path(entry['path']).is_absolute():
                raise TaketwoError(f'performance {name} needs an absolute file path')
            current = _review_file(Path(entry['path']))
            if current['sha1'] != entry.get('sha1'):
                raise TaketwoError(f'performance {name} changed; listen/review again and record the new result')
        info = ffprobe(files['media']['path'])
        if not info['has_audio'] or info['duration'] <= 0:
            raise TaketwoError('performance review media has no playable audio')
        return {**_review_file(path), 'record': record}
    except (OSError, ValueError, TypeError) as exc:
        raise TaketwoError(f'cannot read performance evidence {path}: {exc}') from exc


def record_waiver(by: str, quote: str) -> dict:
    """Freeze a user's choice to judge speech on the finished video instead of a pilot."""
    if not isinstance(by, str) or not by.strip():
        raise TaketwoError('name who waived the listening review')
    if not isinstance(quote, str) or not quote.strip():
        raise TaketwoError('quote the words that waived the listening review')
    return {'version': 1, 'method': 'waived', 'by': by.strip(), 'quote': quote.strip(), 'created': now()}


def check_waiver(path: Path) -> dict:
    try:
        record = json.loads(path.read_text())
        if not isinstance(record, dict) or record.get('version') != 1 or record.get('method') != 'waived':
            raise TaketwoError('waiver must be a listening waiver record')
        for key in ('by', 'quote'):
            if not isinstance(record.get(key), str) or not record[key].strip():
                raise TaketwoError(f'waiver record needs {key}')
        return {**_review_file(path), 'record': record}
    except (OSError, ValueError, TypeError) as exc:
        raise TaketwoError(f'cannot read listening waiver {path}: {exc}') from exc


def speech_preflight(mode: str | None, evidence: list[Path] | None,
                     out: Path | None, bindings: list, waiver: Path | None = None) -> dict:
    # Do not infer speech from model names, prose, tags or a provider's defaults.
    if mode is None and out and out.suffix.lower() in IMAGE_SUFFIXES and not bindings:
        mode = 'none'
    if mode not in ('none', 'pilot', 'reviewed', 'waived'):
        raise TaketwoError('declare --speech none (no generated speech), pilot (a focused audition), reviewed '
                           '(production with listening evidence) or waived (the user judges the finished video)')
    if mode == 'none' and bindings:
        raise TaketwoError('bound spoken script conflicts with --speech none')
    if waiver and mode != 'waived':
        raise TaketwoError('--waiver belongs with --speech waived')
    if mode == 'reviewed':
        if not evidence:
            raise TaketwoError('--speech reviewed requires --performance listening-record.json')
        return {'mode': mode, 'evidence': [check_performance(Path(p)) for p in evidence]}
    if evidence:
        raise TaketwoError('--performance belongs with --speech reviewed')
    if mode == 'waived':
        if not waiver:
            raise TaketwoError('--speech waived requires --waiver listening-waiver.json')
        return {'mode': mode, 'waiver': check_waiver(Path(waiver))}
    return {'mode': mode}


def kie_request(path: str, body: dict | None = None) -> dict:
    r = requests.request('POST' if body is not None else 'GET', KIE + path,
                         headers={'Authorization': 'Bearer ' + env('KIE_API_KEY')},
                         json=body, timeout=120)
    r.raise_for_status()
    result = r.json()
    if result.get('code') != 200:
        raise TaketwoError(f"Kie response {result.get('code')}: {result.get('msg')}")
    return result['data']


def submit(provider: str, request: dict, receipt: Path, estimate: float,
           project: Path, out: Path | None = None, dry_run: bool = False,
           speech: str | None = None, performance: list[Path] | None = None,
           waiver: Path | None = None) -> dict:
    bindings = []
    request = resolve_bindings(request, collect=bindings)
    check_res_fields(request, allow_image_1k=out is not None and out.suffix.lower() in IMAGE_SUFFIXES)
    if provider == 'kie':
        if not isinstance(request.get('model'), str) or not request['model'] or not isinstance(request.get('input'), dict):
            raise TaketwoError('Kie needs an exact model id and an input object')
        label = request['model']
    elif provider == 'hf':
        if not request.get('tool') or not isinstance(request.get('arguments'), dict):
            raise TaketwoError('Higgsfield needs tool and exact arguments from its schema')
        label = request['tool']
    else:
        raise TaketwoError(f'unknown provider: {provider}')
    speech_review = speech_preflight(speech, performance, out, bindings, waiver)
    currency_provider = 'higgsfield' if provider == 'hf' else 'kie'
    if dry_run:
        return {'dry_run': True, 'request': request, 'estimate': estimate,
                'provider': currency_provider, 'speech_review': speech_review}
    if not project.is_dir():
        raise TaketwoError(f'project does not exist: {project}')
    record = dict(provider=provider, label=label, request=request,
                  project=str(project.resolve()), estimate=estimate, created=now(),
                  out=str(out.resolve()) if out else None, state='submission_unknown',
                  jobs=[], event_id=secrets.token_hex(12), speech_review=speech_review)
    with ledger_lock(project):
        if receipt.exists():
            raise TaketwoError(f'{receipt} exists; inspect or resume it instead of submitting twice')
        budget_gate(project, estimate, provider=currency_provider)
        save(receipt, record)
        spend(project, currency_provider, label, estimate, 'credits',
              'reserved; actual bill not yet known', record['event_id'] + ':reserve')
    try:
        if provider == 'kie':
            result = kie_request('/api/v1/jobs/createTask', request)
            jobs = [str(result['taskId'])] if result.get('taskId') else []
        else:
            from higgsfield import hf_call, ids_in_results
            result = hf_call(request['tool'], request['arguments'])
            record['submission_response'] = result
            jobs = ids_in_results(result.get('structured') or {})
            if result.get('isError'):
                raise TaketwoError('Higgsfield returned an error; inspect its receipt before retrying')
        record['submission_response'] = result
        record['jobs'] = jobs
        record['state'] = 'submitted' if jobs else 'submission_unknown'
        save(receipt, record)
        if not jobs:
            raise TaketwoError('No job id returned. Inspect provider history; do not repeat the paid request.')
        return {'receipt': str(receipt), 'jobs': jobs, 'state': record['state']}
    except Exception as exc:
        record['error'] = str(exc)
        save(receipt, record)
        raise


def output_size(path: Path) -> None:
    if path.suffix.lower() in IMAGE_SUFFIXES:
        from PIL import Image
        with Image.open(path) as im:
            w, h = im.size
    elif path.suffix.lower() in ('.mp4', '.mov', '.webm'):
        media = ffprobe(path)
        w, h = media['width'], media['height']
    else:
        return
    # 2026-11-11: checking against 720x1280 refused three paid Seedance 4:3 720p takes (1112x834).
    if not within_720p(w, h):
        raise TaketwoError(f'{path}: provider returned {w}x{h}; more pixels than 720p')


def working_image(path: Path) -> dict:
    """Normalize a temporary still download; keep the original dimensions/hash in its receipt."""
    from PIL import Image, ImageOps
    source_hash = sha1(path)
    with Image.open(path) as source:
        if getattr(source, 'n_frames', 1) != 1:
            raise TaketwoError('working image must be a single still, not an animation')
        source_size = list(source.size)
        orientation = source.getexif().get(274, 1)
        image = ImageOps.exif_transpose(source)
    width, height = image.size
    bounds = (1280, 720) if width >= height else (720, 1280)
    image.thumbnail(bounds, Image.Resampling.LANCZOS)
    changed = image.size != (width, height) or orientation != 1
    if changed:
        # PNG avoids another lossy encode. Other formats follow the requested suffix.
        options = {'quality': 95} if path.suffix.lower() in {'.jpg', '.jpeg', '.webp'} else {}
        image.save(path, **options)
    return {'source_sha1': source_hash, 'source_dimensions': source_size,
            'dimensions': list(image.size), 'resized': image.size != (width, height),
            'orientation_normalized': orientation != 1}


def status(receipt: Path) -> dict:
    record = json.loads(receipt.read_text())
    if not record.get('jobs'):
        raise TaketwoError('Submission is uncertain and has no job id. Recover the exact ID from provider history into this receipt; status never resubmits.')
    outputs = []; states = []; billed = []
    record['status_responses'] = []
    for job in record['jobs']:
        if record['provider'] == 'kie':
            result = kie_request('/api/v1/jobs/recordInfo?taskId=' + urllib.parse.quote(job))
            state = result.get('state')
            if result.get('creditsConsumed') is not None:
                billed.append(float(result['creditsConsumed']))
            if state == 'success':
                outputs.extend(json.loads(result.get('resultJson') or '{}').get('resultUrls') or [])
        else:
            from higgsfield import hf_call
            result = hf_call('job_status', {'jobId': job, 'sync': False})
            if result.get('isError'):
                raise TaketwoError('Higgsfield status returned an error')
            gen = (result.get('structured') or {}).get('generation') or {}
            state = gen.get('status')
            if state == 'completed':
                url = (gen.get('results') or {}).get('rawUrl') or (gen.get('results') or {}).get('url')
                if url:
                    outputs.append(url)
        states.append(state)
        record['status_responses'].append(result)
    complete = all(s in ('success', 'completed') for s in states)
    record.update(state='complete' if complete else 'pending', states=states, checked=now(), urls=outputs)
    if any(s in ('fail', 'failed', 'error', 'canceled', 'cancelled', 'nsfw', 'rejected') for s in states):
        record['state'] = 'failed'
    save(receipt, record)
    if len(billed) == len(record['jobs']) and record['state'] in ('complete', 'failed'):
        amount = sum(billed)
        project = Path(record['project'])
        with ledger_lock(project):
            spend(project, 'kie', record['label'], amount - record['estimate'], 'credits',
                  f'settled to provider bill {amount}', record['event_id'] + ':settle')
        record['billed_credits'] = amount
    if complete:
        if not outputs:
            save(receipt, record)
            raise TaketwoError('Completed job returned no downloadable output; inspect receipt')
        saved = record.get('files', [])
        files = []
        for i, url in enumerate(outputs):
            if not record.get('out'):
                break
            base = Path(record['out'])
            dst = base if i == 0 else base.with_name(f'{base.stem}-{i+1}{base.suffix}')
            matches = next((f for f in saved if f['path'] == str(dst)), None)
            entry = dict(matches or {})
            if not (matches and dst.is_file() and sha1(dst) == matches['sha1']):
                if dst.exists() and not matches:
                    raise TaketwoError(f'{dst} already exists outside this receipt; choose a new output path')
                # A failed transfer must not leave a final file that blocks recovery.
                temp = dst.with_name(dst.stem + '.download-' + secrets.token_hex(4) + dst.suffix)
                try:
                    download(url, temp)
                    image_info = working_image(temp) if dst.suffix.lower() in IMAGE_SUFFIXES else None
                    output_size(temp)
                    entry = {'path': str(dst), 'sha1': sha1(temp)}
                    if image_info is not None:
                        entry['image'] = image_info
                    # Save the expected hash before rename; either interruption is resumable.
                    record['files'] = files + [entry] + [f for f in saved if f['path'] not in {x['path'] for x in files + [entry]}]
                    save(receipt, record)
                    os.replace(temp, dst)
                finally:
                    temp.unlink(missing_ok=True)
            output_size(dst)
            files.append({**entry, 'path': str(dst), 'sha1': sha1(dst)})
            record['files'] = files + [f for f in saved if f['path'] not in {x['path'] for x in files}]
            save(receipt, record)
        record['files'] = files
    save(receipt, record)
    return {k: record[k] for k in ('state', 'states', 'jobs', 'files', 'billed_credits') if k in record}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subs = ap.add_subparsers(dest='command', required=True)
    for name in ('kie', 'hf'):
        p = subs.add_parser(name); actions = p.add_subparsers(dest='action', required=True)
        s = actions.add_parser('submit'); s.add_argument('request'); s.add_argument('--receipt', required=True)
        s.add_argument('--estimate', type=float, required=True); s.add_argument('--out'); s.add_argument('--project'); s.add_argument('--dry-run', action='store_true')
        s.add_argument('--speech', choices=('none', 'pilot', 'reviewed', 'waived'))
        s.add_argument('--performance', action='append', type=Path, help='listening record; repeat for multiple performances')
        s.add_argument('--waiver', type=Path, help='listening waiver record, with --speech waived')
        if name == 'hf':
            actions.add_parser('login'); actions.add_parser('tools')
            m = actions.add_parser('models'); m.add_argument('query', nargs='?'); m.add_argument('--type', default='video')
    s = subs.add_parser('status'); s.add_argument('receipt')
    u = subs.add_parser('upload'); u.add_argument('file')
    r = subs.add_parser('record-performance'); r.add_argument('media', type=Path)
    r.add_argument('--direction', type=Path, required=True); r.add_argument('--findings', type=Path, required=True)
    r.add_argument('--reviewer', required=True); r.add_argument('--verdict', choices=('accepted', 'rejected'), required=True)
    r.add_argument('--out', type=Path, required=True)
    w = subs.add_parser('waive-listening'); w.add_argument('--by', required=True)
    w.add_argument('--quote', required=True); w.add_argument('--out', type=Path, required=True)
    a = ap.parse_args()
    if a.command == 'record-performance':
        if a.out.exists():
            raise TaketwoError('listening record exists; preserve it and use a new output path')
        result = record_performance(a.media, a.direction, a.findings, a.reviewer, a.verdict)
        save(a.out, result)
    elif a.command == 'waive-listening':
        if a.out.exists():
            raise TaketwoError('listening waiver exists; preserve it and use a new output path')
        result = record_waiver(a.by, a.quote)
        save(a.out, result)
    elif a.command == 'status':
        result = status(Path(a.receipt))
    elif a.command == 'upload':
        result = {'url': upload(a.file, prefix='taketwo')}
    elif a.action == 'submit':
        result = submit(a.command, json.loads(Path(a.request).read_text()), Path(a.receipt), a.estimate,
                        project_dir(a.project), Path(a.out) if a.out else None, a.dry_run,
                        a.speech, a.performance, a.waiver)
    else:
        import higgsfield as hf
        if a.action == 'login':
            hf.hf_login(); return
        if a.action == 'models':
            result = hf.hf_models(a.query, a.type)
        else:
            try:
                hf.hf_schema('__list_all__')
            except TaketwoError:
                if not hf._SCHEMAS:
                    raise
            result = hf._SCHEMAS
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (TaketwoError, requests.RequestException, OSError, ValueError) as exc:
        sys.exit(f'refused: {exc}')
