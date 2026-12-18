"""Offline behavior checks for the smaller provider and project interfaces."""
import json
import sys
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
import _common as common
import provider
import workspace
import higgsfield
import voice


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def refused(*args, **kwargs):
        pytest.fail('test attempted a live HTTP request')
    monkeypatch.setattr(requests.sessions.Session, 'request', refused)


@pytest.fixture
def project(tmp_path):
    (tmp_path / 'budget.json').write_text(json.dumps({'usd': 1, 'kie_credits': 100, 'higgsfield_credits': 100}))
    return tmp_path


def exact_request():
    return {'model': 'chosen-current-model', 'input': {'resolution': '720p', 'prompt': 'One unbroken performance.', 'provider_specific': {'seed': 13}}}


def test_project_has_only_populated_state_files(tmp_path, monkeypatch):
    monkeypatch.delenv('TAKETWO_WORKSPACE', raising=False)
    monkeypatch.chdir(tmp_path)
    result = workspace.new_project('new-ad')
    path = Path(result['project'])
    assert path == tmp_path / 'projects' / 'new-ad'
    assert {x.name for x in path.iterdir()} == {'brief.md', 'project.md', 'budget.json'}
    assert all(x.is_file() and x.stat().st_size for x in path.iterdir())
    with pytest.raises(common.TaketwoError, match='resume'):
        workspace.new_project('new-ad')
    with pytest.raises(common.TaketwoError):
        workspace.new_project('../../outside')


def test_new_project_never_writes_into_an_installed_copy(tmp_path, monkeypatch):
    installed, user = tmp_path / 'installed-copy', tmp_path / 'user-folder'
    installed.mkdir(); user.mkdir()
    monkeypatch.setattr(common, 'ROOT', installed)
    monkeypatch.delenv('TAKETWO_WORKSPACE', raising=False)
    monkeypatch.chdir(user)
    first = Path(workspace.new_project('in-cwd')['project'])
    assert first.parent == user / 'projects'
    monkeypatch.chdir(first)
    assert Path(workspace.new_project('from-inside')['project']).parent == user / 'projects'
    monkeypatch.chdir(installed)
    with pytest.raises(common.TaketwoError, match='installed copy'):
        workspace.new_project('in-plugin')
    assert not (installed / 'projects').exists()
    chosen = tmp_path / 'chosen'
    monkeypatch.setenv('TAKETWO_WORKSPACE', str(chosen))
    assert Path(workspace.new_project('in-env')['project']).parent == chosen / 'projects'


def test_new_project_in_a_git_checkout_uses_the_checkout(tmp_path, monkeypatch):
    checkout = tmp_path / 'taketwo'
    (checkout / '.git').mkdir(parents=True); (checkout / 'helpers').mkdir()
    monkeypatch.setattr(common, 'ROOT', checkout)
    monkeypatch.delenv('TAKETWO_WORKSPACE', raising=False)
    monkeypatch.chdir(checkout / 'helpers')
    assert Path(workspace.new_project('in-checkout')['project']).parent == checkout / 'projects'


def test_new_project_reports_an_unwritable_folder(tmp_path, monkeypatch):
    if __import__('os').geteuid() == 0:
        pytest.skip('root can write to any folder')
    locked = tmp_path / 'locked'
    locked.mkdir(); locked.chmod(0o500)
    monkeypatch.delenv('TAKETWO_WORKSPACE', raising=False)
    monkeypatch.chdir(locked)
    try:
        with pytest.raises(common.TaketwoError, match='cannot create'):
            workspace.new_project('no-write')
    finally:
        locked.chmod(0o700)


def test_env_files_fill_only_unset_keys_in_priority_order(tmp_path, monkeypatch):
    root, home = tmp_path / 'root', tmp_path / 'home'
    root.mkdir(); home.mkdir()
    (root / '.env').write_text('T2_A=from-root\n')
    (home / '.env').write_text('T2_A=from-home\nT2_B=from-home\nT2_C=from-home\n')
    monkeypatch.setattr(common, 'ROOT', root)
    monkeypatch.setattr(common, 'STATE_DIR', home)
    for k in ('T2_A', 'T2_B'):
        monkeypatch.setenv(k, '')  # empty counts as unset, and monkeypatch removes the loaded value afterwards
    monkeypatch.setenv('T2_C', 'from-environment')
    assert common.env_files() == [root / '.env', home / '.env']
    assert (common.env('T2_A'), common.env('T2_B'), common.env('T2_C')) == ('from-root', 'from-home', 'from-environment')


def test_budget_zero_null_and_distinct_currencies(project):
    (project / 'budget.json').write_text(json.dumps({'usd': 1, 'kie_credits': 0, 'higgsfield_credits': None}))
    with pytest.raises(common.TaketwoError):
        common.budget_gate(project, 1, force=True)
    common.budget_gate(project, 1000, provider='higgsfield')
    common.spend(project, 'higgsfield', 'video', 1000, 'credits')
    common.budget_gate(project, 1, unit='usd')
    common.spend(project, 'elevenlabs', 'audio', .75, 'usd')
    with pytest.raises(common.TaketwoError):
        common.budget_gate(project, .3, unit='usd', provider='openai')


@pytest.mark.parametrize('resolution', ['1K', '1080p', '1920x1080', '2k', '4K', 1080])
def test_oversized_request_refused_without_call(project, resolution):
    request = exact_request(); request['input']['resolution'] = resolution
    with pytest.raises(common.TaketwoError, match='720'):
        provider.submit('kie', request, project / 'task.json', 10, project)
    assert not (project / 'task.json').exists()
    assert not (project / 'spend.jsonl').exists()


def test_dry_run_preserves_current_model_and_exact_fields(project):
    request = exact_request()
    result = provider.submit('kie', request, project / 'task.json', 10, project, dry_run=True, speech='pilot')
    assert result['request'] == request
    assert not (project / 'spend.jsonl').exists()


@pytest.mark.parametrize('tier', ['2K', '4K', '8K'])
def test_image_output_does_not_allow_higher_generation_tiers(project, tier):
    request = exact_request(); request['input']['resolution'] = tier
    with pytest.raises(common.TaketwoError):
        provider.submit('kie', request, project / 'task.json', 10, project, project / 'still.png')
    assert not (project / 'task.json').exists()
    assert not (project / 'spend.jsonl').exists()


@pytest.mark.parametrize('size,expected', [((1152, 2048), (720, 1280)),
                                         ((1536, 1024), (1080, 720)),
                                         ((1024, 1024), (720, 720)),
                                         ((90, 160), (90, 160))])
def test_native_1k_still_becomes_uncropped_working_image_and_is_reused(project, monkeypatch, size, expected):
    import hashlib
    import io
    from PIL import Image
    original = Image.new('RGBA', size, (0, 255, 0, 100))
    original.paste((255, 0, 0, 31), (0, 0, size[0]//5, size[1]))
    original.paste((0, 0, 255, 220), (size[0]*4//5, 0, size[0], size[1]))
    buffer = io.BytesIO(); original.save(buffer, format='PNG'); payload = buffer.getvalue()
    calls = []; downloads = []
    def api(path, body=None):
        calls.append((path, body))
        if body is not None: return {'taskId': 'image-one'}
        return {'state': 'success', 'creditsConsumed': 10,
                'resultJson': json.dumps({'resultUrls': ['https://example.invalid/native.png']})}
    def download(url, dst):
        downloads.append(url); dst.write_bytes(payload)
    monkeypatch.setattr(provider, 'kie_request', api)
    monkeypatch.setattr(provider, 'download', download)
    request = exact_request(); request['input']['resolution'] = '1K'
    receipt = project / 'task.json'; out = project / 'still.png'
    provider.submit('kie', request, receipt, 10, project, out)
    first = provider.status(receipt)
    second = provider.status(receipt)
    assert calls[0][1] == request
    assert len(downloads) == 1
    assert sum(body is not None for _, body in calls) == 1
    assert first['files'] == second['files']
    entry = second['files'][0]
    assert entry['image']['source_dimensions'] == list(size)
    assert entry['image']['dimensions'] == list(expected)
    assert entry['image']['source_sha1'] == hashlib.sha1(payload).hexdigest()
    assert entry['sha1'] == common.sha1(out)
    with Image.open(out) as im:
        assert im.size == expected and im.mode == 'RGBA'
        assert im.getpixel((0, expected[1]//2)) == (255, 0, 0, 31)
        assert im.getpixel((expected[0]-1, expected[1]//2)) == (0, 0, 255, 220)
    if size == expected:
        assert out.read_bytes() == payload
    assert not list(project.glob('*.download-*'))
    assert common.spent(project, provider='kie') == 10


def test_resized_image_recovers_after_final_rename_is_interrupted(project, monkeypatch):
    from PIL import Image
    submissions = []; downloads = []
    def api(path, body=None):
        if body is not None:
            submissions.append(body); return {'taskId': 'already-paid'}
        return {'state': 'success', 'creditsConsumed': 10,
                'resultJson': json.dumps({'resultUrls': ['https://example.invalid/native.png']})}
    def download(url, dst):
        downloads.append(url)
        Image.new('RGB', (1152, 2048), 'red').save(dst)
    monkeypatch.setattr(provider, 'kie_request', api)
    monkeypatch.setattr(provider, 'download', download)
    request = exact_request(); request['input']['resolution'] = '1k'
    receipt = project / 'task.json'; out = project / 'still.png'
    provider.submit('kie', request, receipt, 10, project, out)
    real_replace = provider.os.replace
    def interrupted(src, dst):
        if Path(dst) == out: raise OSError('interrupted before final rename')
        return real_replace(src, dst)
    monkeypatch.setattr(provider.os, 'replace', interrupted)
    with pytest.raises(OSError, match='interrupted'): provider.status(receipt)
    assert not out.exists() and not list(project.glob('*.download-*'))
    monkeypatch.setattr(provider.os, 'replace', real_replace)
    result = provider.status(receipt)
    assert result['files'][0]['image']['dimensions'] == [720, 1280]
    assert len(submissions) == 1 and len(downloads) == 2
    assert common.spent(project, provider='kie') == 10


def test_working_image_applies_orientation_without_losing_the_frame(project):
    from PIL import Image
    path = project / 'oriented.jpg'
    source = Image.new('RGB', (1536, 1024), 'red')
    exif = source.getexif(); exif[274] = 6
    source.save(path, exif=exif)
    info = provider.working_image(path)
    assert info['source_dimensions'] == [1536, 1024]
    assert info['dimensions'] == [720, 1080]
    assert info['orientation_normalized']
    with Image.open(path) as im:
        assert im.size == (720, 1080) and im.getexif().get(274, 1) == 1


def test_higgsfield_1k_image_dry_run_keeps_exact_provider_schema(project):
    request = {'tool': 'generate_image', 'arguments': {'model': 'exact-image-id', 'resolution': '1K'}}
    result = provider.submit('hf', request, project / 'task.json', 10, project,
                             project / 'still.png', dry_run=True)
    assert result['request'] == request
    assert not (project / 'spend.jsonl').exists()


def test_submit_and_poll_failure_preserve_id_without_resubmission(project, monkeypatch):
    calls = []
    def api(path, body=None):
        calls.append((path, body))
        if body is not None: return {'taskId': 'paid-job'}
        raise requests.ConnectionError('poll interrupted')
    monkeypatch.setattr(provider, 'kie_request', api)
    receipt = project / 'tasks' / 'take.json'
    provider.submit('kie', exact_request(), receipt, 10, project, speech='pilot')
    with pytest.raises(requests.ConnectionError): provider.status(receipt)
    assert json.loads(receipt.read_text())['jobs'] == ['paid-job']
    with pytest.raises(common.TaketwoError, match='exists'):
        provider.submit('kie', exact_request(), receipt, 10, project, speech='pilot')
    assert calls[0][1] == exact_request()
    assert len(calls) == 2
    assert common.spent(project, provider='kie') == 10


def test_uncertain_submit_keeps_reservation_and_never_reposts(project, monkeypatch):
    def api(*args): raise requests.Timeout('submission response lost')
    monkeypatch.setattr(provider, 'kie_request', api)
    receipt = project / 'task.json'
    with pytest.raises(requests.Timeout): provider.submit('kie', exact_request(), receipt, 10, project, speech='pilot')
    assert json.loads(receipt.read_text())['state'] == 'submission_unknown'
    with pytest.raises(common.TaketwoError, match='uncertain'): provider.status(receipt)
    assert common.spent(project, provider='kie') == 10


@pytest.mark.parametrize('bill', [0, 17])
def test_actual_bill_is_settled_once(project, monkeypatch, bill):
    def api(path, body=None):
        if body is not None: return {'taskId': 'one'}
        return {'state': 'success', 'creditsConsumed': bill, 'resultJson': json.dumps({'resultUrls': ['https://example.invalid/take.mp4']})}
    monkeypatch.setattr(provider, 'kie_request', api)
    receipt = project / 'task.json'
    provider.submit('kie', exact_request(), receipt, 10, project, speech='pilot')
    provider.status(receipt); provider.status(receipt)
    assert common.spent(project, provider='kie') == bill
    assert len(common.records(project)) == 2


def test_interrupted_download_recovers_same_job(project, monkeypatch):
    from PIL import Image
    calls = []; attempts = []
    def api(path, body=None):
        calls.append((path, body))
        if body is not None: return {'taskId': 'one'}
        return {'state': 'success', 'creditsConsumed': 10, 'resultJson': json.dumps({'resultUrls': ['https://example.invalid/image.png']})}
    def download(url, dst):
        attempts.append(1)
        if len(attempts) == 1:
            dst.write_bytes(b'partial')
            raise requests.ConnectionError('download interrupted')
        Image.new('RGB', (90, 160), 'red').save(dst)
    monkeypatch.setattr(provider, 'kie_request', api)
    monkeypatch.setattr(provider, 'download', download)
    receipt = project / 'task.json'; out = project / 'image.png'
    provider.submit('kie', exact_request(), receipt, 10, project, out)
    with pytest.raises(requests.ConnectionError): provider.status(receipt)
    assert not out.exists() and not list(project.glob('*.download-*'))
    assert provider.status(receipt)['files'][0]['path'] == str(out)
    provider.status(receipt)
    assert len(attempts) == 2
    assert sum(body is not None for _, body in calls) == 1
    assert common.spent(project, provider='kie') == 10


def test_higgsfield_exact_request_and_existing_job_poll(project, monkeypatch):
    calls = []
    def api(tool, arguments):
        calls.append((tool, arguments))
        if tool == 'generate_video': return {'structured': {'results': [{'jobId': 'hf-one'}]}}
        return {'structured': {'generation': {'status': 'completed', 'results': {'rawUrl': 'https://example.invalid/take.mp4'}}}}
    monkeypatch.setattr(higgsfield, 'hf_call', api)
    request = {'tool': 'generate_video', 'arguments': {'model': 'current-hf-id', 'resolution': '720p', 'references': ['frame']}}
    receipt = project / 'task.json'
    provider.submit('hf', request, receipt, 12, project, speech='none')
    assert provider.status(receipt)['state'] == 'complete'
    assert calls[0] == (request['tool'], request['arguments'])
    assert calls[1] == ('job_status', {'jobId': 'hf-one', 'sync': False})
    assert common.spent(project, provider='higgsfield') == 12
    assert common.spent(project, provider='kie') == 0


def test_720p_is_a_pixel_count_in_any_shape(tmp_path):
    # 2026-11-11: three paid Seedance 4:3 720p takes (1112x834) were refused as "over 720p" and remade at 16:9.
    import subprocess
    for w, h in ((720, 1280), (1280, 720), (1112, 834), (834, 1112), (960, 960), (1470, 630)):
        assert common.within_720p(w, h)
        common.check_res_fields({'width': w, 'height': h})
        common.check_res_fields({'resolution': f'{w}x{h}'})
    for w, h in ((1920, 1080), (1080, 1920), (1440, 1440), (1024, 1024)):
        assert not common.within_720p(w, h)
        with pytest.raises(common.TaketwoError, match='720p'):
            common.check_res_fields({'width': w, 'height': h})
        with pytest.raises(common.TaketwoError, match='720p'):
            common.check_res_fields({'resolution': f'{w}x{h}'})
    for size, ok in (('1112x834', True), ('1920x1080', False)):
        clip = tmp_path / f'{size}.mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=black:s={size}:r=24:d=0.2',
                        '-pix_fmt', 'yuv420p', str(clip)], check=True)
        if ok:
            provider.output_size(clip)
        else:
            with pytest.raises(common.TaketwoError, match='more pixels than 720p'):
                provider.output_size(clip)


def test_elevenlabs_raw_write_requires_budgeted_estimate(project, monkeypatch):
    with pytest.raises(common.TaketwoError, match='estimate'):
        voice.api('POST', '/v1/example', {}, None, None, None, project)
    with pytest.raises(common.TaketwoError, match='exceeds'):
        voice.api('POST', '/v1/example', {}, None, None, None, project, estimate=2)
    assert not (project / 'spend.jsonl').exists()


def test_project_drawer_uses_current_source(project):
    import compose
    from PIL import Image
    drawer = project / 'draw.py'
    code = 'def reveal(frame, t, overlay, draw):\n    frame.paste(COLOR, (0, 0, frame.width, frame.height))\n'
    ovs = [{'kind': 'custom', 'draw': 'reveal', 'at': 0, 'until': 1}]
    results = []
    for color in ('red', 'blue'):
        drawer.write_text(code.replace('COLOR', repr(color)))
        frame = Image.new('RGB', (16, 16))
        compose.load_custom_drawers(ovs, drawer)['reveal'](frame, 0, ovs[0], None)
        results.append(frame.getpixel((0, 0)))
    assert results == [(255, 0, 0), (0, 0, 255)]
