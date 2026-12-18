"""Offline evidence and mastering regressions using generated PCM, no providers."""
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
import audio_finish
import compose
from _common import TaketwoError
from artifacts import file_hash
from measure import audio_report


def wav(path, amplitude=.1, duration=3):
    t = np.arange(round(duration * 48000)) / 48000
    x = (amplitude * np.sin(2 * np.pi * 440 * t)).astype('<f4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', '48000', '-ac', '1',
                    '-i', '-', '-c:a', 'pcm_f32le', str(path)], input=x.tobytes(), check=True)
    return path


def test_absolute_silence_clipping_and_masking(tmp_path):
    silent = wav(tmp_path / 'silent.wav', 0)
    dialogue = wav(tmp_path / 'voice.wav', .1)
    music = wav(tmp_path / 'music.wav', .2)
    clipping = wav(tmp_path / 'clip.wav', 1.5)
    sections = [{'name': 'hook', 'start': 0, 'end': 1}, {'name': 'body', 'start': 1, 'end': 3}]
    result = audio_report(silent, sections, dialogue=dialogue, music=music)
    assert result['status'] == 'measured'
    assert result['mix']['silent'] and result['mix']['rmsDbfs'] is None
    assert result['mix']['integratedLufs'] is None
    assert result['stems']['dialogue']['rmsDbfs'] == pytest.approx(-23.01, abs=.03)
    assert len(result['observations']) == 2
    assert all(o['kind'] == 'masking_candidate' for o in result['observations'])
    assert result['observations'][0]['dialogueMinusSoundtrackDb'] == pytest.approx(-6.02, abs=.03)
    clipped = audio_report(clipping, [])
    assert clipped['mix']['samplesAtOrAboveFullScale'] > 0
    assert clipped['observations'][0]['kind'] == 'full_scale_samples'
    json.dumps(result, allow_nan=False)


def test_missing_corrupt_and_out_of_range_evidence_are_visible(tmp_path):
    src = wav(tmp_path / 'voice.wav')
    result = audio_report(src, [], dialogue={'file': str(src), 'sha256': 'wrong'})
    assert result['status'] == 'failed'
    assert 'hash mismatch' in result['stems']['dialogue']['error']
    assert audio_report(tmp_path / 'missing.wav', [])['status'] == 'failed'
    result = audio_report(src, [{'name': 'too long', 'start': 0, 'end': 4}])
    assert result['status'] == 'failed'
    with pytest.raises(ValueError, match='finite'):
        audio_report(src, [{'start': -1, 'end': 2}])


def test_measured_two_pass_and_silence(tmp_path):
    src = wav(tmp_path / 'voice.wav', .02)
    measurement = audio_finish.measure_loudnorm(src)
    filt = audio_finish.master_filter(measurement)
    assert 'measured_I=' in filt and 'linear=true' in filt
    master = tmp_path / 'master.wav'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(src), '-af', filt,
                    '-c:a', 'pcm_f32le', str(master)], check=True)
    final = audio_finish.measure_loudnorm(master)
    assert final['input']['input_i'] == pytest.approx(-14, abs=.2)
    assert final['input']['input_tp'] <= -1
    silence = audio_finish.measure_loudnorm(wav(tmp_path / 'silent.wav', 0))
    assert silence['status'] == 'silent' and audio_finish.master_filter(silence) == 'anull'
    json.dumps(silence, allow_nan=False)


@pytest.mark.parametrize('stderr,returncode', [('', 1), ('not JSON', 0),
    ('{"input_i":"-inf","input_tp":"-60","input_lra":"0","input_thresh":"-70","target_offset":"inf"}', 0)])
def test_failed_measurement_never_becomes_verified(stderr, returncode, monkeypatch):
    monkeypatch.setattr(audio_finish.subprocess, 'run', lambda *a, **k: SimpleNamespace(stderr=stderr, returncode=returncode))
    with pytest.raises(TaketwoError, match='measurement'):
        audio_finish.measure_loudnorm('unused.wav')


@pytest.mark.parametrize('target', [{'I': 0}, {'TP': 1}, {'LRA': 0}, {'I': float('nan')}])
def test_invalid_targets_refused(target):
    with pytest.raises(TaketwoError, match='must be finite'):
        audio_finish.target_values(target)


def test_compose_verified_evidence_cache_and_target_only_change(tmp_path, monkeypatch):
    src = tmp_path / 'take.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', 'color=blue:s=90x160:r=30:d=3',
                    '-f', 'lavfi', '-i', 'sine=frequency=440:duration=3', '-c:v', 'libx264', '-threads', '1',
                    '-c:a', 'aac', '-shortest', str(src)], check=True)
    wav(tmp_path / 'music.wav', .08)
    data = {'size': [90, 160], 'canvas': [90, 160], 'segments': [{'src': 'take.mp4', 'out': 3}],
            'audio': {'music': {'src': 'music.wav', 'gain_db': -12, 'flatten': False, 'highpass': 0,
                                'fade_in': 0, 'fade_out': 0}}}
    def render(name):
        edl = tmp_path / (name + '.json'); edl.write_text(json.dumps(data))
        result = compose.compose(edl, tmp_path / (name + '.mp4'))
        return result, {e['stage']: e['status'] for e in result['cache']['stages'] if e['status'] in ('executed', 'reused')}
    first, stages = render('first')
    assert all(s == 'executed' for s in stages.values())
    assert first['video_sha256'] == file_hash(Path(first['file']))
    assert first['audio']['mastering'] == 'two-pass'
    for name in ('raw_mix', 'dialogue', 'soundtrack', 'measurement', 'master', 'final_measurement'):
        item = first['audio'][name]
        assert file_hash(Path(item['file'])) == item['sha256']
    data['audio']['music']['gain_db'] = -6
    changed, stages = render('music')
    assert stages['picture'] == stages['dialogue'] == 'reused'
    assert stages['mix'] == stages['soundtrack'] == stages['master'] == 'executed'
    assert changed['audio']['dialogue']['sha256'] == first['audio']['dialogue']['sha256']
    data['audio']['loudnorm'] = {'I': -18, 'TP': -2}
    target, stages = render('target')
    assert stages['picture'] == stages['dialogue'] == stages['soundtrack'] == stages['mix'] == 'reused'
    assert stages['mix-measurement'] == stages['master'] == stages['finish'] == 'executed'
    final = json.loads(Path(target['audio']['final_measurement']['file']).read_text())
    assert final['source_sha256'] == target['video_sha256']
    assert final['input']['input_i'] == pytest.approx(-18, abs=.3)
    Path(target['audio']['dialogue']['file']).write_bytes(b'corrupted evidence')
    recovered, stages = render('repair')
    assert stages['dialogue'] == 'executed' and stages['picture'] == stages['mix'] == stages['master'] == 'reused'
    assert recovered['audio']['dialogue']['sha256'] == first['audio']['dialogue']['sha256']

    original_measure = compose.measure_loudnorm
    calls = []
    def fail_encoded(path, target):
        calls.append(path)
        if len(calls) == 2:
            raise TaketwoError('simulated final encoded measurement failure')
        return original_measure(path, target)
    monkeypatch.setattr(compose, 'measure_loudnorm', fail_encoded)
    data['audio']['loudnorm']['I'] = -19
    failed_edl = tmp_path / 'failed.json'; failed_edl.write_text(json.dumps(data))
    accepted = tmp_path / 'accepted.mp4'; accepted.write_bytes(b'previous accepted delivery')
    with pytest.raises(TaketwoError, match='final encoded measurement failure'):
        compose.compose(failed_edl, accepted, overwrite=True)
    assert accepted.read_bytes() == b'previous accepted delivery'


def test_encoded_delivery_is_checked_separately():
    m = {'status': 'measured', 'target': {'I': -14, 'TP': -1, 'LRA': 11},
         'input': {'input_i': -14.1, 'input_tp': -.7}}
    assert audio_finish.delivery_check(m)['status'] == 'outside_tolerance'
    m['input']['input_tp'] = -1.2
    assert audio_finish.delivery_check(m)['status'] == 'within_tolerance'
    assert audio_finish.delivery_check(m, enabled=False)['status'] == 'not_requested'


def pcm(path):
    return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path),
                                                 '-f', 'f32le', '-']), dtype='<f4')


@pytest.mark.parametrize('flatten', [False, True])
def test_soundtrack_subtraction_matches_authored_music(tmp_path, flatten):
    wav(tmp_path / 'voice.wav', .2)
    wav(tmp_path / 'music.wav', .05)
    music = {'src': 'music.wav', 'gain_db': -3, 'flatten': flatten, 'highpass': 0,
             'fade_in': 0, 'fade_out': 0, 'duck': False}
    edl = {'segments': [], 'audio': {'voice': [{'src': 'voice.wav'}], 'music': music}}
    for name in ('mix', 'dialogue', 'music'):
        (tmp_path / name).mkdir()
    compose._render_mix(edl, tmp_path, tmp_path / 'mix', [], [], 3)
    compose._render_mix(edl, tmp_path, tmp_path / 'dialogue', [], [], 3, dialogue_only=True)
    compose._render_mix({'segments': [], 'audio': {'music': music}}, tmp_path, tmp_path / 'music', [], [], 3)
    output = tmp_path / 'soundtrack.wav'
    audio_finish.soundtrack_residual(tmp_path / 'mix/mix.wav', tmp_path / 'dialogue/mix.wav', output)
    assert pcm(output).shape == pcm(tmp_path / 'music/mix.wav').shape
    assert np.max(np.abs(pcm(output) - pcm(tmp_path / 'music/mix.wav'))) < 3e-8
    zero = tmp_path / 'zero.wav'
    audio_finish.soundtrack_residual(output, output, zero)
    assert np.count_nonzero(pcm(zero)) == 0


@pytest.mark.parametrize('change', ['rate', 'channels', 'frames'])
def test_soundtrack_subtraction_refuses_mismatched_pcm(tmp_path, change):
    raw = wav(tmp_path / 'mix.wav', .1)
    voice = tmp_path / 'voice.wav'
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', str(raw)]
    cmd += {'rate': ['-ar', '44100'], 'channels': ['-ac', '2'], 'frames': ['-t', '2.9']}[change]
    subprocess.run(cmd + ['-c:a', 'pcm_f32le', str(voice)], check=True)
    with pytest.raises(TaketwoError, match='identical sample rates'):
        audio_finish.soundtrack_residual(raw, voice, tmp_path / 'bad.wav')
    assert not (tmp_path / 'bad.wav').exists()
