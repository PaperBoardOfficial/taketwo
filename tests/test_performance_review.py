"""Offline submission/evidence checks. Synthetic audio is not a creative audition."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import wave

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
import provider
import higgsfield
import script
from _common import TaketwoError, spent


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def refuse(*args, **kwargs):
        pytest.fail('attempted live HTTP request')
    monkeypatch.setattr(requests.sessions.Session, 'request', refuse)


@pytest.fixture
def project(tmp_path):
    (tmp_path / 'budget.json').write_text(json.dumps({'kie_credits': 100, 'higgsfield_credits': 100}))
    with wave.open(str(tmp_path / 'read.wav'), 'wb') as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(8000)
        wav.writeframes(b'\x00\x00' * 4000)
    (tmp_path / 'direction.md').write_text('Synthetic fixture: emphasize CHECK, then pause. Not heard speech.')
    (tmp_path / 'findings.md').write_text('0.0–0.5 s: synthetic fixture only; tests file integrity, not acting.')
    return tmp_path


def review(project, verdict='accepted'):
    record = provider.record_performance(project / 'read.wav', project / 'direction.md',
                                        project / 'findings.md', 'synthetic test fixture', verdict)
    path = project / 'performance.json'
    provider.save(path, record)
    return path


def request(name):
    payload = {'resolution': '720p', 'prompt': 'Say: Check this.', 'seed': 13}
    return {'model': 'exact-model', 'input': payload} if name == 'kie' else {'tool': 'generate_video', 'arguments': payload}


@pytest.mark.parametrize('name', ['kie', 'hf'])
@pytest.mark.parametrize('out', [None, 'video.mp4'])
def test_missing_declaration_stops_before_receipt_spend_or_network(project, name, out):
    with pytest.raises(TaketwoError, match='declare --speech'):
        provider.submit(name, request(name), project / 'job.json', 10, project,
                        project / out if out else None)
    assert not (project / 'job.json').exists()
    assert not (project / 'spend.jsonl').exists()


@pytest.mark.parametrize('name', ['kie', 'hf'])
@pytest.mark.parametrize('problem', ['missing', 'rejected', 'asr', 'media', 'direction', 'findings', 'deleted', 'malformed'])
def test_unusable_review_blocks_paid_call(project, name, problem):
    path = review(project, 'rejected' if problem == 'rejected' else 'accepted')
    evidence = [path]
    if problem == 'missing': evidence = None
    elif problem == 'asr':
        record = json.loads(path.read_text()); record['method'] = 'transcript_match'
        path.write_text(json.dumps(record))
    elif problem in ('media', 'direction', 'findings'):
        dst = project / {'media': 'read.wav', 'direction': 'direction.md', 'findings': 'findings.md'}[problem]
        dst.write_bytes(dst.read_bytes() + b'changed')
    elif problem == 'deleted': (project / 'read.wav').unlink()
    elif problem == 'malformed': path.write_text('[]')
    with pytest.raises(TaketwoError):
        provider.submit(name, request(name), project / 'job.json', 10, project,
                        project / 'video.mp4', speech='reviewed', performance=evidence)
    assert not (project / 'job.json').exists()
    assert not (project / 'spend.jsonl').exists()


@pytest.mark.parametrize('name', ['kie', 'hf'])
@pytest.mark.parametrize('mode', ['none', 'pilot', 'reviewed'])
def test_declared_request_stays_exact_and_review_is_local(project, monkeypatch, name, mode):
    calls = []
    def kie(endpoint, body=None):
        calls.append(body); return {'taskId': 'job-one'}
    def hf(tool, arguments):
        calls.append({'tool': tool, 'arguments': arguments})
        return {'structured': {'results': [{'jobId': 'job-one'}]}}
    monkeypatch.setattr(provider, 'kie_request', kie)
    monkeypatch.setattr(higgsfield, 'hf_call', hf)
    req = request(name)
    if mode == 'none':
        req['input' if name == 'kie' else 'arguments']['prompt'] = 'Silent product footage.'
    original = copy.deepcopy(req)
    evidence = [review(project)] if mode == 'reviewed' else None
    dry = provider.submit(name, req, project / 'job.json', 10, project,
                          project / 'video.mp4', dry_run=True, speech=mode, performance=evidence)
    assert dry['request'] == original and not calls
    assert not (project / 'spend.jsonl').exists()
    provider.submit(name, req, project / 'job.json', 10, project,
                    project / 'video.mp4', speech=mode, performance=evidence)
    assert calls == [original] and req == original
    receipt = json.loads((project / 'job.json').read_text())
    assert receipt['speech_review']['mode'] == mode
    if mode == 'reviewed':
        assert receipt['speech_review']['evidence'][0]['record']['reviewer'] == 'synthetic test fixture'
    assert spent(project, provider='kie' if name == 'kie' else 'higgsfield') == 10


def test_dry_run_refuses_stale_review_and_checks_every_speaker(project):
    good = review(project)
    second = project / 'second.json'
    record = json.loads(good.read_text()); record['verdict'] = 'rejected'
    second.write_text(json.dumps(record))
    with pytest.raises(TaketwoError, match='not been accepted'):
        provider.submit('kie', request('kie'), project / 'job.json', 10, project,
                        dry_run=True, speech='reviewed', performance=[good, second])
    (project / 'read.wav').write_bytes(b'changed')
    with pytest.raises(TaketwoError, match='media changed'):
        provider.submit('kie', request('kie'), project / 'job.json', 10, project,
                        dry_run=True, speech='reviewed', performance=[good])
    assert not (project / 'spend.jsonl').exists()


def test_bound_speech_cannot_be_declared_none_even_with_image_suffix(project):
    source = project / 'script.json'
    source.write_text(json.dumps({'revision': 's1', 'segments': {'hook': {'units': ['Check this.']}}}))
    req = request('kie'); req['input']['prompt'] = script.bind(source, 'hook', 'Say {{speech}}')
    with pytest.raises(TaketwoError, match='bound spoken'):
        provider.submit('kie', req, project / 'job.json', 10, project,
                        project / 'frame.png', dry_run=True, speech='none')
    with pytest.raises(TaketwoError, match='declare --speech'):
        provider.submit('kie', req, project / 'job.json', 10, project,
                        project / 'frame.png', dry_run=True)
    result = provider.submit('kie', req, project / 'job.json', 10, project,
                             dry_run=True, speech='pilot')
    assert result['request']['input']['prompt'] == 'Say Check this.'


def test_stills_remain_usable_without_listening(project):
    req = {'model': 'image-id', 'input': {'resolution': '1K', 'prompt': 'A portrait.'}}
    result = provider.submit('kie', req, project / 'job.json', 10, project,
                             project / 'frame.png', dry_run=True)
    assert result['request'] == req and result['speech_review']['mode'] == 'none'


def test_record_requires_real_media_reviewer_and_findings(project, monkeypatch):
    with pytest.raises(TaketwoError, match='name the reviewer'):
        provider.record_performance(project / 'read.wav', project / 'direction.md', project / 'findings.md', '', 'accepted')
    (project / 'findings.md').write_text('   ')
    with pytest.raises(TaketwoError, match='findings must contain'):
        review(project)
    (project / 'findings.md').write_text('Synthetic fixture only.')
    monkeypatch.setattr(provider, 'ffprobe', lambda p: {'has_audio': False, 'duration': .5})
    with pytest.raises(TaketwoError, match='playable audio'):
        review(project)


def test_record_cli_and_offline_submit_cli(project):
    helper = Path(provider.__file__)
    out = project / 'cli-review.json'
    cmd = [sys.executable, str(helper), 'record-performance', str(project / 'read.wav'),
           '--direction', str(project / 'direction.md'), '--findings', str(project / 'findings.md'),
           '--reviewer', 'synthetic fixture', '--verdict', 'accepted', '--out', str(out)]
    subprocess.run(cmd, check=True, capture_output=True)
    assert provider.check_performance(out)['record']['method'] == 'listening'
    existing = subprocess.run(cmd, capture_output=True, text=True)
    assert existing.returncode and 'exists' in existing.stderr
    req = project / 'request.json'; req.write_text(json.dumps(request('kie')))
    run = subprocess.run([sys.executable, str(helper), 'kie', 'submit', str(req),
                          '--receipt', str(project / 'job.json'), '--estimate', '10',
                          '--project', str(project), '--out', str(project / 'video.mp4'),
                          '--speech', 'reviewed', '--performance', str(out), '--dry-run'],
                         capture_output=True, text=True, check=True)
    assert json.loads(run.stdout)['speech_review']['mode'] == 'reviewed'
    assert not (project / 'spend.jsonl').exists()


def test_old_receipt_polls_without_new_evidence_or_resubmission(project, monkeypatch):
    receipt = project / 'old.json'
    receipt.write_text(json.dumps({'provider': 'kie', 'label': 'old-id', 'request': {},
        'project': str(project), 'estimate': 10, 'event_id': 'old', 'jobs': ['old-job'],
        'out': None, 'state': 'submitted'}))
    calls = []
    def api(endpoint, body=None):
        assert body is None
        calls.append(endpoint)
        return {'state': 'success', 'resultJson': json.dumps({'resultUrls': ['https://example.invalid/old.mp4']})}
    monkeypatch.setattr(provider, 'kie_request', api)
    assert provider.status(receipt)['state'] == 'complete'
    assert len(calls) == 1 and not (project / 'spend.jsonl').exists()


def waive(project):
    path = project / 'waiver.json'
    provider.save(path, provider.record_waiver('synthetic fixture', 'Approved: make the video, I will judge it there.'))
    return path


@pytest.mark.parametrize('name', ['kie', 'hf'])
def test_waived_speech_needs_a_waiver_record_and_never_passes_as_listening(project, name):
    path = waive(project)
    checked = provider.speech_preflight('waived', None, project / 'video.mp4', [], path)
    assert checked['mode'] == 'waived' and checked['waiver']['record']['by'] == 'synthetic fixture'
    with pytest.raises(TaketwoError, match='requires --waiver'):
        provider.speech_preflight('waived', None, project / 'video.mp4', [])
    with pytest.raises(TaketwoError, match='belongs with --speech waived'):
        provider.speech_preflight('pilot', None, project / 'video.mp4', [], path)
    with pytest.raises(TaketwoError, match='listening record'):        # a waiver is not listening evidence
        provider.speech_preflight('reviewed', [path], project / 'video.mp4', [])
    for broken in ('[]', json.dumps({'version': 1, 'method': 'waived', 'by': ' ', 'quote': 'x'})):
        path.write_text(broken)
        with pytest.raises(TaketwoError):
            provider.submit(name, request(name), project / 'job.json', 10, project,
                            project / 'video.mp4', speech='waived', waiver=path)
    assert not (project / 'job.json').exists() and not (project / 'spend.jsonl').exists()
    with pytest.raises(TaketwoError):
        provider.record_waiver('', 'quote')


def test_waive_cli_and_offline_submit_cli(project):
    helper = Path(provider.__file__)
    out = project / 'cli-waiver.json'
    cmd = [sys.executable, str(helper), 'waive-listening', '--by', 'synthetic fixture',
           '--quote', 'Script approved, go ahead', '--out', str(out)]
    subprocess.run(cmd, check=True, capture_output=True)
    assert provider.check_waiver(out)['record']['method'] == 'waived'
    existing = subprocess.run(cmd, capture_output=True, text=True)
    assert existing.returncode and 'exists' in existing.stderr
    req = project / 'request.json'; req.write_text(json.dumps(request('kie')))
    run = subprocess.run([sys.executable, str(helper), 'kie', 'submit', str(req),
                          '--receipt', str(project / 'job.json'), '--estimate', '10',
                          '--project', str(project), '--out', str(project / 'video.mp4'),
                          '--speech', 'waived', '--waiver', str(out), '--dry-run'],
                         capture_output=True, text=True, check=True)
    assert json.loads(run.stdout)['speech_review']['mode'] == 'waived'
    assert not (project / 'spend.jsonl').exists()
