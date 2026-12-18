"""Offline checks for audio_view: timbre profile direction, diarization mapping and the comparison image."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
import audio_view

SR = 16000


def write_voice(path, f0, harmonics, seconds=1.5):
    """A harmonic tone with a slow vibrato: harmonics = relative amplitudes of f0, 2*f0, 3*f0 ..."""
    t = np.arange(int(seconds * SR)) / SR
    phase = 2 * np.pi * np.cumsum(f0 * (1 + 0.01 * np.sin(2 * np.pi * 5 * t))) / SR
    x = sum(a * np.sin((k + 1) * phase) for k, a in enumerate(harmonics)).astype(np.float32)
    x = 0.3 * x / np.abs(x).max()
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', str(path)], input=x.tobytes(), check=True)
    return str(path)


@pytest.fixture
def voices(tmp_path):
    deep = write_voice(tmp_path / 'deep.wav', 110, [1.0, 0.8, 0.5, 0.2, 0.1, 0.05])
    light = write_voice(tmp_path / 'light.wav', 190, [0.5, 0.6, 0.7, 0.8, 0.7, 0.6, 0.5, 0.5, 0.4, 0.4, 0.3, 0.3])
    return deep, light


def test_profile_ranks_a_darker_lower_voice_below_a_brighter_one(voices):
    deep, light = (audio_view.profile([p]) for p in voices)
    assert deep['pitch_median_hz'] < light['pitch_median_hz']
    assert deep['brightness_hz'] < light['brightness_hz']
    assert deep['body_share'] > light['body_share']
    assert deep['tilt_db'] < light['tilt_db']


def test_view_stacks_one_row_per_take(voices, tmp_path):
    words = tmp_path / 'w.json'
    words.write_text('{"words": [{"text": "hi", "start": 0.2, "end": 0.5}, {"text": "(gasps)", "start": 0.9, "end": 1.1, "type": "event"}]}')
    out = audio_view.view(list(voices), ['deep', 'light'], str(tmp_path / 'cmp.png'), words=[str(words), None], width=600)
    im = Image.open(out)
    assert im.width == 600 and im.height == 2 * (260 + 70 + 28)


def test_speaker_map_reports_merged_characters():
    table = [{'label': 'host', 'start': 0.0, 'end': 1.0}, {'label': 'goggles', 'start': 1.7, 'end': 2.7}, {'label': 'cap', 'start': 3.4, 'end': 4.4}]
    words = [{'text': 'a', 'start': 0.1, 'end': 0.4, 'speaker': 's0'}, {'text': 'b', 'start': 1.8, 'end': 2.0, 'speaker': 's1'},
             {'text': '(laughs)', 'start': 2.1, 'end': 2.3, 'speaker': 's2', 'type': 'event'}, {'text': 'c', 'start': 3.5, 'end': 3.8, 'speaker': 's1'}]
    r = audio_view.speaker_map(table, words)
    assert r['merged'] == [['cap', 'goggles']] and r['distinct'] is False and r['main']['host'] == 's0'
    words[-1]['speaker'] = 's2'
    assert audio_view.speaker_map(table, words)['distinct'] is True


def test_distinct_voices_reads_the_same_sentences_in_every_voice(monkeypatch, tmp_path):
    import voice
    made, seen = [], {}
    def fake_tts(text, vid, out, model, *a, **k):
        made.append((text, vid, model)); write_voice(out.with_suffix('.wav'), 150, [1.0]); out.with_suffix('.wav').rename(out)
    monkeypatch.setattr(voice, 'tts', fake_tts)
    monkeypatch.setattr(audio_view, 'distinct', lambda clips, out, project=None, language='en': seen.setdefault('clips', clips) and {'distinct': True})
    audio_view.distinct_voices(['host=H', 'goggles=G', 'cap=C'], str(tmp_path / 'v.wav'))
    assert {(t, m) for t, _, m in made} == {(s, 'eleven_flash_v2_5') for s in audio_view.SAME_TEXT}   # same words, same model
    assert [c.split('=')[0] for c in seen['clips']] == ['host', 'goggles', 'cap', 'cap', 'goggles', 'host']   # interleaved
