"""Observable local reuse and recovery, including real compositor stage boundaries."""
import concurrent.futures
import json
import multiprocessing
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
from artifacts import ArtifactCache, file_hash
import compose as compositor


def test_partial_and_corrupt_artifacts_never_count_as_hits(tmp_path):
    cache = ArtifactCache(tmp_path / 'cache')
    def fail(work):
        (work / 'data').write_text('partial')
        raise RuntimeError('interrupted')
    with pytest.raises(RuntimeError):
        cache.stage('picture', {'asset': 'a'}, 'data', fail)
    calls = []
    def build(work):
        calls.append(1); (work / 'data').write_text('complete')
    out = cache.stage('picture', {'asset': 'a'}, 'data', build)
    cache.stage('picture', {'asset': 'a'}, 'data', build)
    assert len(calls) == 1
    out.write_text('damaged')
    cache.stage('picture', {'asset': 'a'}, 'data', build)
    assert len(calls) == 2 and out.read_text() == 'complete'
    assert [e['status'] for e in cache.events] == ['started', 'failed', 'started', 'executed', 'reused', 'invalid', 'started', 'executed']
    assert list((tmp_path / 'cache/picture').glob('*.attempt-*'))


def _concurrent_build(root):
    cache = ArtifactCache(Path(root))
    def build(work):
        time.sleep(.1)
        with (Path(root) / 'executions').open('a') as f:
            f.write('built\n')
        (work / 'data').write_text('complete')
    return str(cache.stage('picture', {'asset': 1}, 'data', build))


def test_same_content_concurrent_processes_build_once(tmp_path):
    with concurrent.futures.ProcessPoolExecutor(max_workers=2, mp_context=multiprocessing.get_context('fork')) as pool:
        results = list(pool.map(_concurrent_build, [str(tmp_path), str(tmp_path)]))
    assert results[0] == results[1]
    assert (tmp_path / 'executions').read_text() == 'built\n'


def test_malformed_manifest_is_rebuilt(tmp_path):
    cache = ArtifactCache(tmp_path)
    def build(work):
        (work / 'data').write_text('complete')
    out = cache.stage('picture', {'asset': 1}, 'data', build)
    manifest = out.parent / 'manifest.json'
    data = json.loads(manifest.read_text()); del data['run']; manifest.write_text(json.dumps(data))
    cache.stage('picture', {'asset': 1}, 'data', build)
    assert cache.events[-1]['status'] == 'executed'
    assert any(e['status'] == 'invalid' for e in cache.events)


@pytest.fixture
def edit(tmp_path):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=s=90x160:r=30:d=0.6',
                    '-f', 'lavfi', '-i', 'sine=frequency=440:duration=0.6', '-c:v', 'libx264', '-threads', '1',
                    '-c:a', 'aac', '-shortest', str(tmp_path / 'take.mp4')], check=True)
    (tmp_path / 'words.json').write_text(json.dumps({'words': [{'text': 'Hello', 'start': 0, 'end': .5}]}))
    data = {'size': [90, 160], 'canvas': [180, 320], 'fps': 30, 'segments': [{'src': 'take.mp4', 'out': .6}],
            'captions': {'words': 'words.json', 'style': 'box', 'size': 24}, 'audio': {'loudnorm': None}}
    return tmp_path, data


def render(edit, data=None, name='ad'):
    root, original = edit
    path = root / f'{name}.json'
    path.write_text(json.dumps(original if data is None else data))
    return compositor.compose(path, root / f'{name}.mp4')


def stages(result):
    return {x['stage']: x['status'] for x in result['cache']['stages'] if x.get('status') in ('executed', 'reused')}


def expected_stages(picture, mix, finish):
    return {'picture': picture, 'mix': mix, 'dialogue': mix, 'soundtrack': mix, 'mix-measurement': mix,
            'master': mix, 'finish': finish, 'final-measurement': finish}


def audio_bytes(path):
    return subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-vn', '-f', 'f32le', '-'])


def test_caption_change_reuses_mix_and_renamed_inputs_reuse_all(edit):
    root, data = edit
    first = render(edit)
    assert stages(first) == expected_stages('executed', 'executed', 'executed')
    data['captions']['style'] = 'stroke'
    second = render(edit, name='caption-variant')
    assert stages(second) == expected_stages('executed', 'reused', 'executed')
    assert audio_bytes(first['file']) == audio_bytes(second['file'])
    shutil.copyfile(root / 'words.json', root / 'renamed-words.json')
    shutil.copyfile(root / 'take.mp4', root / 'renamed-take.mp4')
    data['captions']['words'] = 'renamed-words.json'; data['segments'][0]['src'] = 'renamed-take.mp4'; data['id'] = 'unrelated-label'
    third = render(edit, name='renamed')
    assert stages(third) == expected_stages('reused', 'reused', 'reused')
    assert file_hash(Path(second['file'])) == file_hash(Path(third['file']))


def test_audio_change_reuses_picture_and_preview_reuses_mix(edit):
    root, data = edit
    render(edit)
    data['segments'][0]['gain_db'] = -6
    changed = render(edit, name='quieter')
    assert stages(changed) == expected_stages('reused', 'executed', 'executed')
    data['size'] = [180, 320]
    (root / 'preview.json').write_text(json.dumps(data))
    preview = compositor.compose(root / 'preview.json', root / 'preview.mp4', preview=True)
    assert stages(preview)['mix'] == 'reused'


def test_failed_finish_reuses_completed_work_and_keeps_previous_delivery(edit, monkeypatch):
    root, data = edit
    target = root / 'accepted.mp4'; target.write_bytes(b'accepted earlier cut')
    original = compositor._finish
    def fail(picture, mix, duration, work):
        assert picture.exists() and mix.exists()
        (work / 'final.mp4').write_bytes(b'partial mux')
        raise RuntimeError('simulated mux failure')
    monkeypatch.setattr(compositor, '_finish', fail)
    path = root / 'edl.json'; path.write_text(json.dumps(data))
    with pytest.raises(RuntimeError, match='simulated mux'):
        compositor.compose(path, target, overwrite=True)
    assert target.read_bytes() == b'accepted earlier cut'
    monkeypatch.setattr(compositor, '_finish', original)
    recovered = compositor.compose(path, target, overwrite=True)
    assert stages(recovered) == expected_stages('reused', 'reused', 'executed')
    assert target.read_bytes() != b'accepted earlier cut'


def test_word_content_mutation_invalidates_picture_and_still_enforces_speech_guard(edit):
    root, data = edit
    render(edit)
    words = {'words': [{'text': 'Goodbye', 'start': .1, 'end': .5}]}
    (root / 'words.json').write_text(json.dumps(words))
    assert stages(render(edit, name='new-words'))['picture'] == 'executed'
    words['words'][0]['inferred'] = True
    (root / 'words.json').write_text(json.dumps(words))
    with pytest.raises(compositor.TaketwoError, match='no listening'):
        render(edit, name='unheard')


def test_source_replaced_at_same_path_invalidates_picture_and_mix(edit):
    root, data = edit
    render(edit)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=red:s=90x160:r=30:d=0.6',
                    '-f', 'lavfi', '-i', 'sine=frequency=880:duration=0.6', '-c:v', 'libx264', '-threads', '1',
                    '-c:a', 'aac', '-shortest', str(root / 'take.mp4')], check=True)
    assert stages(render(edit, name='new-take')) == expected_stages('executed', 'executed', 'executed')


def test_replaced_endcard_logo_invalidates_picture(edit):
    from PIL import Image
    root, data = edit
    Image.new('RGB', (20, 20), 'red').save(root / 'logo.png')
    data['endcard'] = {'start': .2, 'logo': 'logo.png', 'logo_y': 80}
    first = render(edit)
    Image.new('RGB', (20, 20), 'blue').save(root / 'logo.png')
    second = render(edit, name='new-logo')
    assert stages(second) == expected_stages('executed', 'reused', 'executed')
    assert file_hash(Path(first['file'])) != file_hash(Path(second['file']))


def test_external_grade_cannot_be_reused_without_inventory(edit):
    root, data = edit
    lut = root / 'look.cube'; lut.write_text('first LUT')
    data['segments'][0]['grade'] = f'lut3d=file={lut}'
    def specs():
        return compositor._stage_specs(data, root, [.6], [0], .6, 90, 160, 30, False)
    assert specs()[2] is False
    data['cache_dependencies'] = ['look.cube']
    first = specs(); lut.write_text('second LUT'); second = specs()
    assert second[2] is True and first[0] != second[0] and first[1] == second[1]


def test_cache_does_not_require_fonts_for_a_picture_without_text(edit, monkeypatch):
    _, data = edit
    data.pop('captions')
    monkeypatch.setattr(compositor, 'FONT_DIRS', [])
    first = render(edit)
    assert stages(first)['picture'] == 'executed'
    assert stages(render(edit, name='again'))['picture'] == 'reused'


def test_custom_drawer_requires_explicit_dependency_inventory_to_reuse_picture(edit, monkeypatch):
    root, data = edit
    data['overlays'] = [{'kind': 'custom', 'draw': 'fixture', 'at': 0, 'until': .6}]
    (root / 'draw.py').write_text('def fixture(*args): pass\n')
    monkeypatch.setattr(compositor, 'load_custom_drawers', lambda ovs, module=None: {'fixture': lambda *args: None})
    render(edit)
    assert stages(render(edit, name='again'))['picture'] == 'executed'
    dep = root / 'art.txt'; dep.write_text('one'); data['cache_dependencies'] = ['art.txt']
    render(edit, name='declared')
    assert stages(render(edit, name='declared-again'))['picture'] == 'reused'
    dep.write_text('two')
    assert stages(render(edit, name='dependency-changed'))['picture'] == 'executed'


def test_project_drawing_edit_changes_actual_picture_and_preserves_audio(edit):
    import numpy as np
    root, data = edit
    data.pop('captions')
    data['overlays'] = [{'kind': 'custom', 'draw': 'fill', 'at': 0, 'until': .6}]
    data['cache_dependencies'] = []
    drawer = root / 'draw.py'
    def write(color):
        drawer.write_text(f'def fill(frame, t, overlay, draw):\n    frame.paste({color!r}, (0, 0, frame.width, frame.height))\n')
    write('red'); first = render(edit)
    write('blue'); second = render(edit, name='changed')
    assert stages(second) == expected_stages('executed', 'reused', 'executed')
    assert audio_bytes(first['file']) == audio_bytes(second['file'])
    pixels = []
    for result in (first, second):
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', result['file'], '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        pixels.append(np.frombuffer(raw, dtype=np.uint8).reshape(160, 90, 3)[80, 45])
    assert pixels[0][0] > 200 and pixels[0][2] < 30
    assert pixels[1][2] > 200 and pixels[1][0] < 30
