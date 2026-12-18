"""Offline checks for the voice helper's design, v3/v4 TTS and measurement pieces (no paid calls)."""
import base64
import json
import sys
from pathlib import Path

import numpy as np
import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
import _common as common
import voice


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def refused(*args, **kwargs):
        pytest.fail('test attempted a live HTTP request')
    monkeypatch.setattr(requests.sessions.Session, 'request', refused)


@pytest.fixture
def project(tmp_path):
    (tmp_path / 'budget.json').write_text(json.dumps({'usd': 1, 'kie_credits': 0, 'higgsfield_credits': 0}))
    return tmp_path


def w(text, start=0.0):
    return {'text': text, 'start': start, 'end': start + 0.1}


def test_spoken_words_drops_single_and_multiword_tags():
    words = [w('[smug]'), w('It'), w('was'), w('ELEVEN.'), w('[catching'), w('his'), w('breath]'), w('Wait...')]
    assert [x['text'] for x in voice.spoken_words(words)] == ['It', 'was', 'ELEVEN.', 'Wait...']


def test_display_words_restores_script_spelling_only_when_words_match():
    timed = [w('It'), w('was'), w('ELEVEN.')]
    assert [x['text'] for x in voice.display_words(timed, 'It was eleven.')] == ['It', 'was', 'eleven.']
    # a different word or count keeps the timed text rather than forcing the script onto the audio
    assert [x['text'] for x in voice.display_words(timed, 'It was twelve.')] == ['It', 'was', 'ELEVEN.']
    assert [x['text'] for x in voice.display_words(timed, 'It was eleven, man.')] == ['It', 'was', 'ELEVEN.']


def test_v3_v4_tts_send_only_documented_settings():
    assert voice.tts_settings('eleven_v4', 0.5, 0.75, 0.3, 1.1, True) == {'stability': 0.5, 'similarity_boost': 0.75}
    assert voice.tts_settings('eleven_v3', 0.0, 0.8, 0.3, 1.1, True) == {'stability': 0.0, 'similarity_boost': 0.8}
    legacy = voice.tts_settings('eleven_multilingual_v2', 0.5, 0.75, 0.3, 1.1, False)
    assert legacy['style'] == 0.3 and legacy['speed'] == 1.1 and legacy['use_speaker_boost'] is False


def test_pitch_stats_counts_breaks_and_range():
    f0 = np.array([150.0] * 20 + [np.nan] * 5 + [150.0, 300.0, 150.0] + [200.0] * 20)
    s = voice.pitch_stats(f0)
    assert s['pitch_breaks_per_s'] > 0                     # 150 -> 300 -> 150 is two 12-semitone jumps
    assert s['pitch_range_st'] > 0 and 140 < s['pitch_median_hz'] < 210
    flat = voice.pitch_stats(np.array([150.0] * 50))
    assert flat['pitch_breaks_per_s'] == 0 and flat['pitch_range_st'] == 0
    assert voice.pitch_stats(np.array([np.nan] * 5))['pitch_median_hz'] is None


def test_design_sends_guidance_seed_and_charges_by_preview_text(project, monkeypatch, tmp_path):
    sent = {}

    class Response:
        status_code = 200
        def json(self):
            return {'previews': [{'audio_base_64': base64.b64encode(b'mp3').decode(), 'generated_voice_id': f'g{i}', 'duration_secs': 4.2} for i in range(3)]}

    def post(url, headers=None, json=None, timeout=None):
        sent.update(json); return Response()
    monkeypatch.setattr(voice.requests, 'post', post)
    monkeypatch.setattr(voice, 'env', lambda k: 'key')
    text = 'Zero, man. I— I\'ve never sued anybody. Like, ever. Wait, eleven?! No way... okay, okay. Ohhh, it\'s warm!'
    out = tmp_path / 'design'
    previews = voice.design('Native American English. Male, early 30s.', out, text, 'eleven_ttv_v3', project, guidance=35, seed=22, prefix='g35-s22')
    assert sent['guidance_scale'] == 35 and sent['seed'] == 22 and sent['text'] == text and 'auto_generate_text' not in sent
    assert [Path(p['file']).name for p in previews] == ['g35-s22-p1.mp3', 'g35-s22-p2.mp3', 'g35-s22-p3.mp3']
    saved = json.loads((out / 'g35-s22.request.json').read_text())
    assert saved['request']['guidance_scale'] == 35 and saved['previews'][2]['generated_voice_id'] == 'g2'
    assert common.spent(project, unit='usd', provider='elevenlabs') == pytest.approx(round(len(text) / 1000 * 0.30, 4))
