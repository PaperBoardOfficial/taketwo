import json, subprocess, sys
from pathlib import Path
import numpy as np, pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "helpers"))
import cutpoints
from _common import TaketwoError

SR = 16000


def tone_clip(tmp_path, spans, total=3.0, name="t.wav"):
    """Silence with 220 Hz tones over the given (start, end) spans."""
    t = np.arange(int(total * SR)) / SR; a = np.zeros_like(t)
    for s, e in spans:
        m = (t >= s) & (t < e); a[m] = 0.5 * np.sin(2 * np.pi * 220 * t[m])
    raw = (a * 32767).astype(np.int16).tobytes(); out = tmp_path / name
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", str(out)], input=raw, check=True)
    return str(out)


def test_quiet_point_lands_in_the_gap(tmp_path):
    clip = tone_clip(tmp_path, [(0.5, 1.0), (1.4, 2.0)])
    q = cutpoints.quiet_point(clip, 0.95, 1.45)
    assert 1.02 <= q <= 1.38


def test_onset_finds_the_tone_start_not_the_transcript_guess(tmp_path):
    clip = tone_clip(tmp_path, [(1.0, 1.6)])
    assert abs(cutpoints.onset(clip, 1.24) - 1.0) <= 0.03   # transcript said 1.24, sound starts at 1.0


def test_onset_ignores_a_breath_before_the_word(tmp_path):
    t = np.arange(int(2.0 * SR)) / SR; a = np.zeros_like(t)
    a[(t >= 0.6) & (t < 0.9)] = 0.008 * np.sin(2 * np.pi * 220 * t[(t >= 0.6) & (t < 0.9)])   # a breath, about 36 dB under the word
    a[(t >= 1.0) & (t < 1.5)] = 0.5 * np.sin(2 * np.pi * 220 * t[(t >= 1.0) & (t < 1.5)])
    out = tmp_path / "b.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", str(out)], input=(a * 32767).astype(np.int16).tobytes(), check=True)
    assert abs(cutpoints.onset(str(out), 1.1) - 1.0) <= 0.03


def test_plan_pads_and_cuts_between_words(tmp_path):
    clip = tone_clip(tmp_path, [(0.5, 1.0), (1.5, 2.0), (2.3, 2.8)])
    words = [{"text": "a", "start": 0.55, "end": 1.0}, {"text": "b", "start": 1.5, "end": 2.0}, {"text": "c", "start": 2.3, "end": 2.8}]
    p = cutpoints.plan(clip, words, keep=(0, 2))
    assert 0.42 <= p["in"] <= 0.47          # 50 ms before the measured onset at 0.5
    assert 2.02 <= p["out"] <= 2.28         # in the gap before word c, not at its transcript start
    assert p["out_gap"].startswith("check")  # 300 ms gap


def test_release_waits_for_the_tone_to_end(tmp_path):
    clip = tone_clip(tmp_path, [(0.5, 1.3)])
    words = [{"text": "a", "start": 0.5, "end": 1.1}]        # transcript ends the word 0.2 s early
    p = cutpoints.plan(clip, words)
    assert 1.34 <= p["out"] <= 1.45                            # release at 1.3 plus 80 ms, not 1.18


def test_plan_refuses_padding_outside_the_window(tmp_path):
    clip = tone_clip(tmp_path, [(0.5, 1.0)])
    with pytest.raises(TaketwoError):
        cutpoints.plan(clip, [{"text": "a", "start": 0.5, "end": 1.0}], pre=0.5)


def test_seams_flags_a_clipped_onset_and_a_long_pause(tmp_path):
    clip = tone_clip(tmp_path, [(0.5, 1.0), (1.02, 1.3), (2.0, 2.5)], total=3.0)
    r = cutpoints.seams(clip, [1.05, 1.3])
    assert any("speech still sounding" in f for f in r[0]["flags"])   # cut at 1.05 while the second tone sounds
    assert any("silence after the cut" in f for f in r[1]["flags"])    # 0.7 s of silence after 1.3
