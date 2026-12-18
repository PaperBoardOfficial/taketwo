"""video-use audio rules adopted 2026-10-15: section level balance, music ramp-out, audio events as beats (offline, no providers)."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
import compose
import cutpoints
import measure
import review

SR = 16000


def write(path, x, sr=SR):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', str(path)],
                   input=np.asarray(x, np.float32).tobytes(), check=True)
    return str(path)


def tone(seconds, amp, f=220.0, sr=SR):
    t = np.arange(int(seconds * sr)) / sr
    return amp * np.sin(2 * np.pi * f * t)


def timeline(parts, sr=SR):
    """parts: [(seconds, amplitude)] -> one signal; amplitude 0 = silence."""
    return np.concatenate([tone(s, a, sr=sr) if a else np.zeros(int(s * sr)) for s, a in parts])


def test_level_balance_flags_loud_effect_and_quiet_end_card(tmp_path):
    # speech 0-1 s and 2-3 s at 0.1, an effect in the gap 1.3-1.6 s at 0.4 (12 dB over), end card 4-5 s at 0.005 (26 dB under)
    mix = write(tmp_path / 'mix.wav', timeline([(1, .1), (.3, 0), (.3, .4), (.4, 0), (1, .1), (1, 0), (1, .005)]))
    words = [{'text': 'one', 'start': 0.0, 'end': 1.0}, {'text': 'two', 'start': 2.0, 'end': 3.0}]
    r = measure.level_balance(mix, words, [{'name': 'gasp', 'start': 1.3, 'end': 1.6}], (4.0, 5.0), duration=5.0)
    kinds = {o['kind']: o for o in r['observations']}
    assert kinds['effect_louder_than_speech']['byDb'] == pytest.approx(12.0, abs=0.5)
    assert kinds['endcard_far_under_dialogue']['byDb'] > 15
    assert 'music_only_louder_than_dialogue' not in kinds          # mix-only no-speech spans are reported, never flagged


def test_level_balance_uses_stems_for_overlap_and_music(tmp_path):
    speech = timeline([(2, .1), (1, 0)]); bed = timeline([(1, .02), (.5, .3), (1.5, .3)])  # effect overlaps speech; loud music after
    write(tmp_path / 'd.wav', speech); write(tmp_path / 's.wav', bed); write(tmp_path / 'mix.wav', speech + bed)
    words = [{'text': 'hello', 'start': 0.0, 'end': 2.0}]
    fx = [{'name': 'pop', 'start': 1.0, 'end': 1.5}]
    alone = measure.level_balance(str(tmp_path / 'mix.wav'), words, fx, duration=3.0)
    assert alone['effects'][0]['db'] is None and 'overlaps speech' in alone['effects'][0]['note']
    stems = measure.level_balance(str(tmp_path / 'mix.wav'), words, fx, dialogue=str(tmp_path / 'd.wav'), soundtrack=str(tmp_path / 's.wav'), duration=3.0)
    kinds = [o['kind'] for o in stems['observations']]
    assert 'effect_louder_than_speech' in kinds and 'music_only_louder_than_dialogue' in kinds


def test_edl_audio_spans_reads_sfx_and_custom_end_card(tmp_path):
    write(tmp_path / 'pop.wav', tone(0.5, .1))
    edl = {'segments': [], 'audio': {'sfx': [{'src': 'pop.wav', 'at': 2.0}]},
           'overlays': [{'kind': 'custom', 'draw': 'endcard', 'at': 8.0, 'until': 10.0}]}
    (tmp_path / 'edit.json').write_text(json.dumps(edl))
    effects, card = review.edl_audio_spans(str(tmp_path / 'edit.json'), 10.0)
    assert effects[0]['start'] == 2.0 and effects[0]['end'] == pytest.approx(2.5, abs=0.02) and card == (8.0, 10.0)


def test_music_until_ramps_out_and_stays_silent(tmp_path):
    write(tmp_path / 'music.wav', tone(4, .2), sr=48000)
    music = {'src': 'music.wav', 'gain_db': 0, 'flatten': False, 'highpass': 0, 'fade_in': 0, 'fade_out': 0.5, 'duck': False, 'until': 1.5}
    (tmp_path / 'mix').mkdir()
    compose._render_mix({'segments': [], 'audio': {'music': music}}, tmp_path, tmp_path / 'mix', [], [], 3)
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(tmp_path / 'mix/mix.wav'), '-ac', '1', '-f', 'f32le', '-']), '<f4')
    sr = 48000
    assert len(x) == pytest.approx(3 * sr, abs=sr // 100)              # padded to the full duration
    assert np.abs(x[int(0.5 * sr):int(0.9 * sr)]).max() > 0.1           # playing before the ramp
    assert np.abs(x[int(1.55 * sr):]).max() < 1e-4                       # silent after until


def test_validate_warns_when_music_runs_under_the_end_card(tmp_path):
    write(tmp_path / 'music.wav', tone(3, .1), sr=48000)
    write(tmp_path / 'clip.wav', tone(3, .1), sr=48000)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=black:s=64x64:r=30:d=3', '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p', str(tmp_path / 'clip.mp4')], check=True)
    edl = {'size': [64, 64], 'fps': 30, 'segments': [{'src': 'clip.mp4', 'in': 0, 'out': 3}],
           'audio': {'music': {'src': 'music.wav'}}, 'endcard': {'start': 2.0}}
    (tmp_path / 'edit.json').write_text(json.dumps(edl))
    assert any('end card' in w for w in compose.validate(tmp_path / 'edit.json')['warnings'])
    edl['audio']['music']['until'] = 2.0; (tmp_path / 'edit.json').write_text(json.dumps(edl))
    assert not any('end card' in w for w in compose.validate(tmp_path / 'edit.json')['warnings'])


def test_cut_plan_keeps_a_laugh_after_the_last_word_and_seams_flag_cuts_inside_events(tmp_path):
    # word 0.2-0.8, laugh 0.9-1.6, silence, next word 2.5-3.0
    clip = write(tmp_path / 'take.wav', timeline([(.2, 0), (.6, .2), (.1, 0), (.7, .1), (.9, 0), (.5, .2), (.5, 0)]))
    words = [{'text': 'punchline', 'start': 0.2, 'end': 0.8}, {'text': '(laughs)', 'start': 0.9, 'end': 1.6, 'type': 'event'},
             {'text': 'next', 'start': 2.5, 'end': 3.0}]
    p = cutpoints.plan(clip, words, keep=(0, 1))
    assert p['kept_events'] == ['(laughs)'] and p['out'] >= 1.6
    flagged = cutpoints.seams(clip, [1.2], words)[0]['flags']
    assert any('audio event' in f for f in flagged)
