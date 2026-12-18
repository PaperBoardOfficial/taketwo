"""Measure a video the way an editor would, from pixels and samples. Nothing is guessed.

    scripts/taketwo run measure <video> [--words words.json] [--out analysis/] [--sheets-fps 4]
    scripts/taketwo run measure facts <measure.json> <start> <end>       # one part's numbers as a sentence

Writes <out>/measure.json, <out>/report.md (readable numbers) and <out>/sheets/sheet_NN.png (timestamped
contact sheets: 4 fps, 6 x 8 tiles = 12 s per sheet). Read the sheets yourself, tile by tile; the numbers tell
you where to look.

What is in measure.json (all times in seconds, video timelines at 10 fps):
  source   width, height, fps, duration, has_audio
  region   the ad's own pixels inside a screen recording (static app chrome removed), or null
  cuts     hard cuts (scene change > 0.25)
  video    per-frame luminance, contrast, saturation, motion, sharpness, redDominance; windows for white flashes,
           blur, colour-wash EVENTS (red rising > 0.10 above the ad's own median, with strength; a red garment or a
           warm lamp sits in the baseline and never fires), desaturated background, low saturation,
           low motion; dark caption-box on/off events with vertical position; dominant colours per 2 s
  audio    integrated LUFS, true peak, loudness per 100 ms, voice pitch (median, p10, p90, per 4 s), music bed,
           sound-effect onsets, pauses between words, pace per 2 s, stressed words
  pace     words, speech seconds, words per second, wpm, speech fill, syllables per second (if words given)

Words come from `transcribe.py` ([{"text","start","end"}]). Without them the audio part skips pauses and pace.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import ffprobe  # noqa: E402

VFPS = 10
VW = 270
TINT_JUMP = 0.10


def frames(src: str, w: int, h: int, fps: int, crop=None) -> np.ndarray:
    vh = int(round(VW * h / w / 2) * 2)
    vf = (f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}," if crop else "") + f"fps={fps},scale={VW}:{vh}:flags=area"
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    n = len(raw) // (VW * vh * 3)
    return np.frombuffer(raw[: n * VW * vh * 3], dtype=np.uint8).reshape(n, vh, VW, 3)


def ad_region(src: str, w: int, h: int):
    """Pixels that never change are app chrome; the bounding box of the moving pixels is the ad."""
    fr = frames(src, w, h, 2).astype(np.int16)
    if len(fr) < 4:
        return None
    moving = fr.std(axis=0).mean(axis=2) > 6
    rows = np.where(moving.mean(axis=1) > 0.15)[0]; cols = np.where(moving.mean(axis=0) > 0.15)[0]
    if not len(rows) or not len(cols):
        return None
    sx = w / fr.shape[2]; sy = h / fr.shape[1]
    x0, x1, y0, y1 = int(cols[0] * sx), int((cols[-1] + 1) * sx), int(rows[0] * sy), int((rows[-1] + 1) * sy)
    if (x1 - x0) * (y1 - y0) / (w * h) > 0.92:
        return None
    return (x0 // 2 * 2, y0 // 2 * 2, (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2)


def windows(mask, fps: float, min_len: float = 0.15) -> list[list[float]]:
    out = []; start = None
    for i, m in enumerate(list(mask) + [False]):
        if m and start is None:
            start = i
        if not m and start is not None:
            if (i - start) / fps >= min_len:
                out.append([round(start / fps, 2), round(i / fps, 2)])
            start = None
    return out


# ---------- audio ----------
def wav_samples(src: str, sr: int = 16000) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def ebur128(src: str) -> dict:
    out = subprocess.run(["ffmpeg", "-nostdin", "-i", src, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    def grab(key):
        m = re.findall(key + r":\s*(-?[0-9.]+)", out)
        return float(m[-1]) if m else None
    return {"integratedLufs": grab("I"), "loudnessRange": grab("LRA"), "truePeakDb": grab("Peak")}



def audio_report(video, sections, dialogue=None, music=None, sfx=None):
    """Absolute sample/loudness evidence for aligned files and explicit sections.

    A stem is a path, or {file, sha256, provenance}. Camera audio is not isolated
    speech. Energy, clipping and masking candidates require listening; these
    measurements neither detect spoken words nor establish pronunciation quality.
    Sections are {name, start, end} in the final timeline. No normalization of the
    sample envelope is performed, and measurement failures stay visible.
    """
    from artifacts import file_hash
    sections = list(sections or [])
    for row in sections:
        a, b = float(row['start']), float(row['end'])
        if not math.isfinite(a) or not math.isfinite(b) or a < 0 or b <= a:
            raise ValueError('audio section needs finite 0 <= start < end')
    sr = 48000
    observations = []

    def db(value):
        return round(20 * math.log10(value), 3) if value > 0 else None

    def sample_levels(x):
        peak = float(np.max(np.abs(x))) if x.size else 0.0
        rms = float(np.sqrt(np.mean(x.astype(np.float64) ** 2))) if x.size else 0.0
        return {'rmsDbfs': db(rms), 'samplePeakDbfs': db(peak), 'silent': peak == 0,
                'samplesAtOrAboveFullScale': int(np.sum(np.abs(x) >= 1.0)),
                'duration': round(len(x) / sr, 6)}

    def loudness(path, start=None, end=None):
        cmd = ['ffmpeg', '-nostdin', '-v', 'info', '-i', str(path), '-map', '0:a:0']
        filt = (f'atrim=start={start}:end={end},asetpts=PTS-STARTPTS,' if start is not None else '')
        proc = subprocess.run(cmd + ['-af', filt + 'ebur128=peak=true', '-f', 'null', '-'],
                              capture_output=True, text=True, check=True)
        summary = proc.stderr[proc.stderr.rfind('Summary:'):]
        def grab(key):
            found = re.search(key + r':\s*(-?(?:[0-9.]+|inf))', summary)
            if not found:
                raise ValueError(f'missing loudness field {key}')
            value = float(found[1])
            return value if math.isfinite(value) else None
        return {'integratedLufs': grab('I'), 'loudnessRange': grab('LRA'), 'truePeakDb': grab('Peak')}

    def read(source, name):
        source = {'file': str(source)} if isinstance(source, (str, Path)) else dict(source)
        result = {'file': str(source['file']), 'provenance': source.get('provenance', 'caller-supplied aligned audio')}
        try:
            digest = file_hash(Path(source['file']))
            if source.get('sha256') and source['sha256'] != digest:
                raise ValueError('audio evidence hash mismatch')
            result['sha256'] = digest
            inventory = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0',
                                        '-show_entries', 'stream=channels', '-of', 'json', result['file']],
                                       capture_output=True, text=True, check=True)
            channels = int(json.loads(inventory.stdout)['streams'][0]['channels'])
            result['channels'] = channels
            proc = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', result['file'],
                                   '-map', '0:a:0', '-vn', '-ar', str(sr),
                                   '-f', 'f32le', '-'], capture_output=True, check=True)
            x = np.frombuffer(proc.stdout, dtype='<f4').reshape(-1, channels)
            if not len(x) or not np.isfinite(x).all():
                raise ValueError('missing or nonfinite decoded samples')
            result.update(status='measured', **sample_levels(x))
            result.update(loudness(result['file']))
            # EBU's -70 floor for silence is not a measured integrated level.
            if result['silent']:
                result['integratedLufs'] = None
            result['sections'] = []
            for row in sections:
                a, b = float(row['start']), float(row['end'])
                if b > len(x) / sr + 1 / sr:
                    raise ValueError(f"section {row.get('name', '')} exceeds audio duration")
                levels = sample_levels(x[round(a * sr):round(b * sr)])
                levels.update(loudness(result['file'], a, b))
                if levels['silent']:
                    levels['integratedLufs'] = None
                result['sections'].append({**row, **levels})
            if result['samplesAtOrAboveFullScale']:
                observations.append({'kind': 'full_scale_samples', 'source': name,
                                     'count': result['samplesAtOrAboveFullScale'],
                                     'meaning': 'Clipping candidate, inspect the audio and source waveform.'})
        except (OSError, ValueError, KeyError, IndexError, subprocess.SubprocessError) as exc:
            result.update(status='failed', error=str(exc))
        return result

    mix = read(video, 'mix')
    stems = {k: read(v, k) for k, v in {'dialogue': dialogue, 'music': music, 'sfx': sfx}.items() if v is not None}
    d = stems.get('dialogue', {})
    if d.get('status') == 'measured':
        for i, section in enumerate(d['sections']):
            beds = [stem['sections'][i]['rmsDbfs'] for name, stem in stems.items()
                    if name != 'dialogue' and stem.get('status') == 'measured']
            powers = [10 ** (v / 10) for v in beds if v is not None]
            if section['rmsDbfs'] is not None and powers:
                margin = section['rmsDbfs'] - 10 * math.log10(sum(powers))
                if margin < 6:
                    observations.append({'kind': 'masking_candidate', 'section': section.get('name'),
                                         'start': section['start'], 'end': section['end'],
                                         'dialogueMinusSoundtrackDb': round(margin, 3),
                                         'meaning': 'Section-average stem energy margin below 6 dB; listen to overlapping sounds.'})
    return {'status': 'measured' if mix.get('status') == 'measured' and all(s.get('status') == 'measured' for s in stems.values()) else 'failed',
            'mix': mix, 'sections': mix.get('sections', []), 'stems': stems, 'observations': observations,
            'limitations': ['Sample energy is not speech detection or pronunciation verification.',
                            'Camera dialogue evidence can contain ambience or source music.',
                            'Section averages can hide brief masking; separate stems share the unmastered timeline.',
                            'No audio was heard by this measurement function.']}


def _mono(path, sr: int = 16000) -> np.ndarray:
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path), '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    return np.frombuffer(raw, np.float32)


def active_level(x: np.ndarray, start: float, end: float, sr: int = 16000, span_db: float = 20.0, floor_db: float = -70.0):
    """Level of the active part of a window (dB): mean power of the 20 ms frames within span_db of the window's loudest,
    so pauses between words or the silence around a breath do not drag the number down. None when nothing sounds."""
    seg = x[max(0, int(start * sr)):max(0, int(end * sr))]
    h = int(0.01 * sr); n = 2 * h
    if seg.size < n:
        return None
    db = np.array([10 * math.log10(float(np.mean(seg[i:i + n].astype(np.float64) ** 2)) + 1e-20) for i in range(0, seg.size - n + 1, h)])
    top = float(db.max())
    if top < floor_db:
        return None
    act = db[db >= top - span_db]
    return round(10 * math.log10(float(np.mean(10 ** (act / 10)))), 2)


def speech_spans(words: list, join_gap: float = 0.35) -> list[tuple[float, float]]:
    spans = []
    for w in sorted((w for w in words if w.get('type', 'word') == 'word'), key=lambda w: float(w['start'])):
        a, b = float(w['start']), float(w['end'])
        if spans and a - spans[-1][1] <= join_gap:
            spans[-1] = (spans[-1][0], max(spans[-1][1], b))
        else:
            spans.append((a, b))
    return spans


def level_balance(mix, words: list, effects: list[dict], endcard: tuple[float, float] | None = None,
                  dialogue=None, soundtrack=None, duration: float | None = None, min_music_gap: float = 0.5) -> dict:
    """video-use's section check (2026-10-15): effects louder than speech, an end card far under the dialogue, music-only
    stretches louder than the dialogue are bugs. Speech spans come from the export's transcript words; effects are
    {name, start, end} from the EDL; endcard is (start, end). With compose's dialogue and soundtrack stems, an effect is
    measured on the soundtrack stem and speech on the dialogue stem, so overlapping sounds separate; on the mix alone an
    effect that overlaps speech is reported as not measured. Measurements, not listening."""
    x = _mono(mix); d = _mono(dialogue) if dialogue else x; s = _mono(soundtrack) if soundtrack else None
    dur = duration or len(x) / 16000
    spans = speech_spans(words)
    speech = [{'start': round(a, 3), 'end': round(b, 3), 'db': active_level(d, a, b)} for a, b in spans]
    speech = [p for p in speech if p['db'] is not None]
    med = round(float(np.median([p['db'] for p in speech])), 2) if speech else None
    obs, eff = [], []
    for e in effects:
        a, b = float(e['start']), float(e['end'])
        near = min(speech, key=lambda p: 0 if p['start'] <= a <= p['end'] or a <= p['start'] <= b else min(abs(p['start'] - b), abs(a - p['end'])), default=None)
        overlaps = any(p['start'] < b and a < p['end'] for p in speech)
        if overlaps and s is None:
            eff.append({**e, 'db': None, 'note': 'overlaps speech; pass compose stems to separate'}); continue
        lvl = active_level(s if s is not None else x, a, b)
        row = {**e, 'db': lvl, 'speech_db': near['db'] if near else None, 'speech_at': near['start'] if near else None}
        if lvl is not None and near and lvl - near['db'] > 0:
            row['minus_speech_db'] = round(lvl - near['db'], 2)
            obs.append({'kind': 'effect_louder_than_speech', 'name': e.get('name'), 'start': a, 'end': b, 'byDb': row['minus_speech_db'],
                        'meaning': f"{e.get('name', 'effect')} is {row['minus_speech_db']:.1f} dB above the speech next to it; sit it under the speech."})
        eff.append(row)
    card = None
    if endcard:
        a, b = endcard; lvl = active_level(x, a, b); card = {'start': a, 'end': b, 'db': lvl}
        if lvl is not None and med is not None and med - lvl >= 15:
            obs.append({'kind': 'endcard_far_under_dialogue', 'start': a, 'end': b, 'byDb': round(med - lvl, 2),
                        'meaning': 'End card at least 15 dB under the dialogue: the close sounds like it dropped out.'})
    music_only, t = [], 0.0
    taken = sorted([(p['start'], p['end']) for p in speech] + [(float(e['start']), float(e['end'])) for e in effects]
                   + ([tuple(endcard)] if endcard else []))
    for a, b in taken + [(dur, dur)]:
        if a - t >= min_music_gap:
            # With the soundtrack stem this is the music itself; on the mix it is everything without speech (take splashes and
            # ambience included), which is reported but not flagged: a dunk's splash may rightly be louder than the dialogue.
            lvl = active_level(s if s is not None else x, t, a)
            music_only.append({'start': round(t, 3), 'end': round(a, 3), 'db': lvl, 'measured_on': 'soundtrack stem' if s is not None else 'mix (not flagged)'})
            if s is not None and lvl is not None and med is not None and lvl > med:
                obs.append({'kind': 'music_only_louder_than_dialogue', 'start': round(t, 3), 'end': round(a, 3), 'byDb': round(lvl - med, 2),
                            'meaning': 'Music in a stretch without speech or effects is louder than the dialogue.'})
        t = max(t, b)
    return {'dialogue_median_db': med, 'speech_spans': speech, 'effects': eff, 'endcard': card, 'music_only': music_only,
            'observations': obs, 'stems': {'dialogue': str(dialogue) if dialogue else None, 'soundtrack': str(soundtrack) if soundtrack else None},
            'limitations': ['Active-frame energy, not loudness perception or listening.',
                            'Speech spans come from transcript words; a mis-timed or missing word moves them.',
                            'On the mix alone, take ambience and music sit inside every window.']}


def frame_rms(x: np.ndarray, sr: int = 16000, win: float = 0.1) -> np.ndarray:
    n = int(sr * win); k = len(x) // n
    if k == 0:
        return np.array([])
    return 20 * np.log10(np.sqrt((x[: k * n].reshape(k, n) ** 2).mean(axis=1) + 1e-12))


def pitch_track(x: np.ndarray, sr: int = 16000, frame: float = 0.04, hop: float = 0.02, fmin: int = 70, fmax: int = 400):
    n = int(sr * frame); h = int(sr * hop); lo, hi = int(sr / fmax), int(sr / fmin)
    ts, f0s, per = [], [], []
    for i in range(0, len(x) - n, h):
        seg = x[i:i + n] * np.hanning(n)
        if np.sqrt((seg ** 2).mean()) < 0.01:
            ts.append(i / sr); f0s.append(np.nan); per.append(0.0); continue
        seg = seg - seg.mean()
        ac = np.correlate(seg, seg, "full")[n - 1:]
        ac = ac / (ac[0] + 1e-9)
        j = lo + int(np.argmax(ac[lo:hi])); p = float(ac[j])
        ts.append(i / sr); f0s.append(sr / j if p > 0.5 else np.nan); per.append(p)
    return np.array(ts), np.array(f0s), np.array(per)


def spectral_flatness(x: np.ndarray, sr: int = 16000, win: float = 0.05) -> np.ndarray:
    n = int(sr * win); k = len(x) // n
    if k == 0:
        return np.array([])
    S = np.abs(np.fft.rfft(x[: k * n].reshape(k, n) * np.hanning(n), axis=1)) + 1e-9
    return np.exp(np.log(S).mean(axis=1)) / S.mean(axis=1)


def audio_metrics(src: str, words: list[dict], duration: float) -> dict | None:
    x = wav_samples(src); sr = 16000
    if not len(x):
        return None
    rms100 = frame_rms(x)
    ts, f0, per = pitch_track(x)
    speech = np.zeros(len(ts), bool)
    for w in words:
        speech |= (ts >= w["start"] - 0.05) & (ts <= w["end"] + 0.05)
    if not words:
        speech[:] = True
    voiced = speech & ~np.isnan(f0)
    pitch = {"medianHz": float(np.nanmedian(f0[voiced])) if voiced.any() else None, "p10Hz": float(np.nanpercentile(f0[voiced], 10)) if voiced.any() else None,
             "p90Hz": float(np.nanpercentile(f0[voiced], 90)) if voiced.any() else None, "voicedRatio": float(voiced.sum() / max(1, speech.sum()))}
    pw = []
    for a in np.arange(0, duration, 4.0):
        m = voiced & (ts >= a) & (ts < a + 4)
        pw.append({"start": round(float(a), 1), "medianHz": round(float(np.nanmedian(f0[m])), 1) if m.any() else None})
    gap_mask = np.zeros(len(x), bool)
    bounds = [(0.0, words[0]["start"])] if words else [(0.0, duration)]
    bounds += [(words[i]["end"], words[i + 1]["start"]) for i in range(len(words) - 1)]
    if words:
        bounds.append((words[-1]["end"], duration))
    for a, b in bounds:
        if b - a >= 0.4:
            gap_mask[int((a + 0.15) * sr): int(max(a + 0.15, b - 0.15) * sr)] = True
    gaps = x[gap_mask]
    gap_db = float(20 * np.log10(np.sqrt((gaps ** 2).mean() + 1e-12))) if len(gaps) > sr * 0.5 else None
    flat = spectral_flatness(gaps) if len(gaps) > sr * 0.5 else np.array([])
    tonal = float((flat < 0.2).mean()) if len(flat) else None
    onsets = []
    for i in range(1, len(rms100)):
        t = i * 0.1
        if rms100[i] - rms100[i - 1] > 6 and rms100[i] > -32 and not any(w["start"] - 0.15 <= t <= w["end"] + 0.15 for w in words):
            onsets.append(round(t, 1))
    quiet = gap_mask.copy()
    for o in onsets:
        quiet[int(max(0, o - 0.2) * sr): int(min(duration, o + 1.0) * sr)] = False
    qg = x[quiet]
    bed_db = float(20 * np.log10(np.sqrt((qg ** 2).mean() + 1e-12))) if len(qg) > sr * 1.0 else None
    music = bool(bed_db is not None and bed_db > -42 and tonal is not None and tonal > 0.5)
    pauses = [{"at": round(words[i]["end"], 2), "seconds": round(words[i + 1]["start"] - words[i]["end"], 2)} for i in range(len(words) - 1) if words[i + 1]["start"] - words[i]["end"] >= 0.25]
    pace = [{"start": round(float(a), 1), "wps": round(sum(1 for w in words if a <= w["start"] < a + 2) / 2, 1)} for a in np.arange(0, max(0.0, duration - 2.0) + 0.001, 1.0)]
    wr = []
    for w in words:
        s, e = int(w["start"] * sr), int(max(w["end"], w["start"] + 0.05) * sr)
        seg = x[s:e]
        if len(seg):
            wr.append((w["text"], round(w["start"], 2), float(20 * np.log10(np.sqrt((seg ** 2).mean() + 1e-12)))))
    q = np.percentile([r[2] for r in wr], 75) if wr else 0
    stressed = [{"word": t, "at": a, "db": round(d, 1)} for t, a, d in wr if d >= q][:40]
    return {**ebur128(src), "loudness100ms": [round(float(v), 1) for v in rms100], "pitch": pitch, "pitchWindows": pw, "musicBed": music,
            "gapLoudnessDb": round(gap_db, 1) if gap_db is not None else None, "bedLoudnessDb": round(bed_db, 1) if bed_db is not None else None,
            "gapTonality": round(tonal, 2) if tonal is not None else None, "sfxOnsets": onsets, "pauses": pauses, "paceWindows": pace, "stressedWords": stressed}


# ---------- video ----------
def kmeans_colours(px: np.ndarray, k: int = 4, it: int = 8) -> list[str]:
    rng = np.random.default_rng(0); c = px[rng.choice(len(px), k, replace=False)].astype(np.float32)
    for _ in range(it):
        d = ((px[:, None, :] - c[None, :, :]) ** 2).sum(axis=2); a = d.argmin(axis=1)
        for j in range(k):
            if (a == j).any():
                c[j] = px[a == j].mean(axis=0)
    d = ((px[:, None, :] - c[None, :, :]) ** 2).sum(axis=2); a = d.argmin(axis=1)
    share = sorted([(float((a == j).mean()), c[j]) for j in range(k)], key=lambda s: -s[0])
    return ["#%02x%02x%02x" % tuple(int(v) for v in col) for _, col in share]


def native_flashes(src: str, crop=None) -> list[float]:
    vf = (f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}," if crop else "") + "signalstats,metadata=print:key=lavfi.signalstats.YAVG"
    out = subprocess.run(["ffmpeg", "-nostdin", "-i", src, "-vf", vf, "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    ts = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", out)]; ys = [float(m) for m in re.findall(r"YAVG=([0-9.]+)", out)]
    flashes = []
    for k in range(2, min(len(ts), len(ys)) - 2):
        base = np.median(ys[max(0, k - 30):k])
        if ys[k] > 150 and ys[k] > base * 1.45 and ys[k - 1] <= base * 1.45:
            flashes.append(round(ts[k], 2))
    return flashes


def video_metrics(src: str, w: int, h: int, duration: float, crop) -> dict | None:
    fr = frames(src, w, h, VFPS, crop); n = len(fr)
    if n == 0:
        return None
    f = fr.astype(np.float32)
    lum = (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]) / 255.0
    mx = f.max(axis=3); mn = f.min(axis=3); sat = np.where(mx > 0, (mx - mn) / (mx + 1e-6), 0)
    lum_mean = lum.mean(axis=(1, 2)); contrast = lum.std(axis=(1, 2)); sat_mean = sat.mean(axis=(1, 2))
    red = ((f[..., 0] - (f[..., 1] + f[..., 2]) / 2) / 255.0).mean(axis=(1, 2))
    motion = np.concatenate([[0.0], np.abs(np.diff(lum, axis=0)).mean(axis=(1, 2))])
    lap = np.abs(lum[:, 1:-1, 1:-1] * 4 - lum[:, :-2, 1:-1] - lum[:, 2:, 1:-1] - lum[:, 1:-1, :-2] - lum[:, 1:-1, 2:])
    sharp = lap.var(axis=(1, 2)) * 1000
    p10 = np.percentile(lum.reshape(n, -1), 10, axis=1); p90 = np.percentile(lum.reshape(n, -1), 90, axis=1)
    cw = fr.shape[2] // 3
    centre_sat = sat[:, :, cw:2 * cw].mean(axis=(1, 2)); edge_sat = np.concatenate([sat[:, :, :cw], sat[:, :, 2 * cw:]], axis=2).mean(axis=(1, 2))
    desat_bg = (edge_sat < 0.12) & (centre_sat > edge_sat + 0.12)
    flash = (lum_mean > 0.85) & (contrast < 0.12)
    blur = np.zeros(n, bool); base = None
    for i in range(n):
        if motion[i] > 0.25 or base is None:
            base = sharp[i]
        base = max(base * 0.995, sharp[i])
        blur[i] = contrast[i] > 0.1 and sharp[i] < 0.55 * base
    red_base = float(np.median(red)); tint = red > red_base + TINT_JUMP
    lowsat = (sat_mean < 0.15) & (contrast > 0.15)
    static = motion < 0.012
    dark = lum < 0.12; bright = lum > 0.85
    row_dark = dark.mean(axis=2); row_bright = bright.mean(axis=2)
    box_rows = (row_dark > 0.25) & (row_bright > 0.02)
    caption_events = []; cur = None; prev_sig = None
    for i in range(n):
        rows = np.where(box_rows[i])[0]; present = len(rows) >= 3
        y = float(rows.mean() / fr.shape[1]) if present else None
        sig = bright[i, rows.min():rows.max() + 1, :].mean(axis=0) > 0.15 if present else None
        changed = present and prev_sig is not None and len(sig) == len(prev_sig) and (np.logical_and(sig, prev_sig).sum() / max(1, np.logical_or(sig, prev_sig).sum())) < 0.55
        prev_sig = sig
        if present and cur is None:
            cur = [i, y]
        if (not present or (cur and (abs(y - cur[1]) > 0.08 or changed))) and cur is not None:
            if (i - cur[0]) / VFPS >= 0.2:
                caption_events.append({"start": round(cur[0] / VFPS, 2), "end": round(i / VFPS, 2), "y": round(cur[1], 2)})
            cur = [i, y] if present else None
    if cur is not None and (n - cur[0]) / VFPS >= 0.2:
        caption_events.append({"start": round(cur[0] / VFPS, 2), "end": round(n / VFPS, 2), "y": round(cur[1], 2)})
    colours = []
    for a in np.arange(0, duration, 2.0):
        i0, i1 = int(a * VFPS), min(n, int((a + 2) * VFPS))
        if i1 <= i0:
            break
        colours.append({"start": round(float(a), 1), "colours": kmeans_colours(fr[i0:i1:2, ::3, ::3, :].reshape(-1, 3))})
    r = lambda arr: [round(float(v), 3) for v in arr]
    return {"fps": VFPS, "frames": n, "nativeFlashes": native_flashes(src, crop), "luminance": r(lum_mean), "shadowP10": r(p10), "highlightP90": r(p90), "contrast": r(contrast), "saturation": r(sat_mean),
            "motion": r(motion), "sharpness": r(sharp), "redDominance": r(red), "redBaseline": round(red_base, 3),
            "flashes": [a for a, b in windows(flash, VFPS, 0.05)], "blurWindows": windows(blur, VFPS, 0.3),
            "tintEvents": [{"start": a, "end": b, "strength": round(float(red[int(a * VFPS):max(int(a * VFPS) + 1, int(b * VFPS))].mean() - red_base), 3)} for a, b in windows(tint, VFPS, 0.3)],
            "desaturatedBackgroundWindows": windows(desat_bg, VFPS, 0.5), "lowSaturationWindows": windows(lowsat, VFPS, 1.0), "staticCameraWindows": windows(static, VFPS, 1.0),
            "captionBoxEvents": caption_events, "dominantColours": colours,
            "summary": {"meanLuminance": round(float(lum_mean.mean()), 3), "meanShadowP10": round(float(p10.mean()), 3), "meanHighlightP90": round(float(p90.mean()), 3), "meanSaturation": round(float(sat_mean.mean()), 3),
                        "meanMotion": round(float(motion.mean()), 4), "meanSharpness": round(float(sharp.mean()), 2)}}


def scene_cuts(src: str) -> list[float]:
    out = subprocess.run(["ffmpeg", "-nostdin", "-i", src, "-vf", "select='gt(scene,0.25)',showinfo", "-vsync", "vfr", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    return [round(float(m), 2) for m in re.findall(r"pts_time:([0-9.]+)", out) if float(m) > 0.2]


def contact_sheets(src: str, out_dir: Path, duration: float, fps: int = 4, cols: int = 6, rows: int = 8) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    per = cols * rows; secs = per / fps; paths = []
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    for i in range(max(1, math.ceil((duration - 0.05) / secs))):
        ss = i * secs
        if ss >= duration - 0.05:
            break
        out = out_dir / f"sheet_{i + 1:02d}.png"
        # drawtext stamps time relative to the seek, so add the sheet's base offset into the label
        vf = f"fps={fps},scale=240:-2,drawtext=fontfile={font}:text='%{{eif\\:trunc({ss}+t)\\:d}}.%{{eif\\:trunc(mod({ss}+t\\,1)*10)\\:d}}s':x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=3,tile={cols}x{rows}:padding=2:color=black"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{secs:.3f}", "-i", src, "-vf", vf, "-frames:v", "1", str(out)], capture_output=True, check=True)
        if out.exists():
            paths.append(out)
    return paths


# ---------- pace + report ----------
def count_syllables(text: str) -> int:
    n = 0
    for w in re.findall(r"[a-zA-Z']+", text.lower()):
        w = re.sub(r"[^a-z]", "", w)
        if not w:
            continue
        s = len(re.findall(r"[aeiouy]+", w))
        if w.endswith("e") and not w.endswith("le") and s > 1:
            s -= 1
        n += max(1, s)
    return n


def pace_metrics(words: list[dict], duration: float) -> dict | None:
    if not words:
        return None
    spans = []; cur = [words[0]["start"], words[0]["end"]]
    for w in words[1:]:
        if w["start"] - cur[1] > 0.5:
            spans.append(cur); cur = [w["start"], w["end"]]
        else:
            cur[1] = w["end"]
    spans.append(cur)
    speech = sum(b - a for a, b in spans)
    text = " ".join(w["text"] for w in words)
    syl = count_syllables(text)
    return {"words": len(words), "speechSeconds": round(speech, 2), "wordsPerSecond": round(len(words) / speech, 2) if speech else 0, "wpm": round(len(words) / speech * 60) if speech else 0,
            "speechFill": round(speech / duration, 2) if duration else 0, "syllables": syl, "syllablesPerSecond": round(syl / speech, 2) if speech else 0, "firstWordAt": round(words[0]["start"], 2), "lastWordEnd": round(words[-1]["end"], 2)}


def w(x):
    return ", ".join(f"{a:.1f}-{b:.1f}s" for a, b in x) if x else "none"


def report(m: dict) -> str:
    s, v, a, p = m["source"], m.get("video") or {}, m.get("audio") or {}, m.get("pace")
    j = lambda xs: ", ".join(xs) or "none"
    lines = ["# Measurements", "%dx%d %s fps, %.2f s, audio: %s" % (s["width"], s["height"], s["fps"], s["duration"], s["has_audio"]),
             "Ad region inside a screen recording: %s" % (m["region"] or "whole file"), "Hard cuts at: " + j(str(c) for c in m["cuts"])]
    if p:
        lines.append("Pace: %d words in %s s of speech = %s words/s (%s wpm), %s syl/s, speech fills %d%%; first word %s s, last word ends %s s" % (p["words"], p["speechSeconds"], p["wordsPerSecond"], p["wpm"], p["syllablesPerSecond"], int(p["speechFill"] * 100), p["firstWordAt"], p["lastWordEnd"]))
    if v:
        sm = v["summary"]
        lines += ["White flashes at: " + j(str(t) for t in v["nativeFlashes"]),
                  "Colour-wash events (a real edit tint; a garment or lamp never shows here): " + j("%s-%ss strength %s" % (e["start"], e["end"], e["strength"]) for e in v["tintEvents"]),
                  "Blur windows: %s. Low-saturation windows: %s. Background-desaturated windows (subject in colour): %s. Low-motion windows: %s" % (w(v["blurWindows"]), w(v["lowSaturationWindows"]), w(v["desaturatedBackgroundWindows"]), w(v["staticCameraWindows"])),
                  "Dark caption boxes (start-end@y, 0=top): " + j("%s-%s@%s" % (c["start"], c["end"], c["y"]) for c in v["captionBoxEvents"][:40]),
                  "Light: mean luminance %s, shadows p10 %s, highlights p90 %s, saturation %s, motion %s (mean frame-to-frame change; compare with the source's own number), sharpness %s" % (sm["meanLuminance"], sm["meanShadowP10"], sm["meanHighlightP90"], sm["meanSaturation"], sm["meanMotion"], sm["meanSharpness"]),
                  "Dominant colours per 2 s: " + "; ".join("%ss %s" % (c["start"], " ".join(c["colours"][:3])) for c in v["dominantColours"])]
    if a:
        pt = a.get("pitch") or {}
        lines += ["Loudness: %s LUFS, range %s LU, peak %s dBTP" % (a.get("integratedLufs"), a.get("loudnessRange"), a.get("truePeakDb")),
                  "Voice pitch: %s Hz median (%s to %s); per 4 s: %s" % (round(pt["medianHz"]) if pt.get("medianHz") else "-", round(pt.get("p10Hz") or 0), round(pt.get("p90Hz") or 0), " ".join("%ss %s" % (x["start"], round(x["medianHz"]) if x["medianHz"] else "-") for x in a["pitchWindows"])),
                  "Music bed: %s (gap loudness %s dB, tonality %s). Sound effects at: %s" % (a["musicBed"], a.get("gapLoudnessDb"), a.get("gapTonality"), j(str(t) for t in a["sfxOnsets"])),
                  "Pauses >= 0.25 s: " + j("%ss (%ss)" % (x["at"], x["seconds"]) for x in a["pauses"]),
                  "Pace per 2 s (words/s): " + " ".join(str(x["wps"]) for x in a["paceWindows"]),
                  "Loudest words: " + ", ".join(x["word"] for x in a["stressedWords"][:14])]
    return "\n".join(lines) + "\n"


def part_facts(m: dict, start: float, end: float) -> str:
    v = m.get("video") or {}
    if not v:
        return ""
    inwin = lambda x: x[0] < end and x[1] > start
    facts = []
    fps = v["fps"]; a, b = int(start * fps), int(math.ceil(end * fps))
    mo = v["motion"][a:b]; lu = v["luminance"][a:b]; p10 = v.get("shadowP10", [])[a:b]; p90 = v.get("highlightP90", [])[a:b]; sa = v["saturation"][a:b]
    if mo:
        mean = sum(mo) / len(mo)
        facts.append(f"motion {mean:.3f} (mean frame-to-frame change; the source part's own number is the reference)")
    if lu:
        facts.append(f"light: luminance {sum(lu) / len(lu):.2f}, shadows p10 {sum(p10) / len(p10):.2f}, highlights p90 {sum(p90) / len(p90):.2f}, saturation {sum(sa) / len(sa):.2f}" if p10 and p90 else f"light: luminance {sum(lu) / len(lu):.2f}, saturation {sum(sa) / len(sa):.2f}")
    if any(inwin(x) for x in v["desaturatedBackgroundWindows"]):
        facts.append("measured: background desaturated with the subject in colour")
    elif any(inwin(x) for x in v["lowSaturationWindows"]):
        facts.append("measured: low saturation")
    ev = [e for e in v["tintEvents"] if e["start"] < end and e["end"] > start]
    if ev:
        facts.append("colour-wash event(s): " + ", ".join(f"{e['start']}-{e['end']}s strength {e['strength']}" for e in ev))
    if any(inwin(x) for x in v["blurWindows"]):
        facts.append("a blur window inside the part")
    fl = [t for t in v["nativeFlashes"] if start <= t < end]
    if fl:
        facts.append("white flash at " + ", ".join(str(t) for t in fl))
    return "; ".join(facts)


def measure(src: str, words: list[dict], out_dir: Path, sheets_fps: int = 4) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = ffprobe(src)
    crop = ad_region(src, meta["width"], meta["height"])
    m = {"source": meta, "region": {"x": crop[0], "y": crop[1], "w": crop[2], "h": crop[3]} if crop else None, "cuts": scene_cuts(src),
         "pace": pace_metrics(words, meta["duration"]), "audio": audio_metrics(src, words, meta["duration"]) if meta["has_audio"] else None,
         "video": video_metrics(src, meta["width"], meta["height"], meta["duration"], crop)}
    (out_dir / "measure.json").write_text(json.dumps(m))
    (out_dir / "report.md").write_text(report(m))
    sheets = contact_sheets(src, out_dir / "sheets", meta["duration"], sheets_fps)
    return {"measure": str(out_dir / "measure.json"), "report": str(out_dir / "report.md"), "sheets": [str(p) for p in sheets]}


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "facts":
        m = json.load(open(sys.argv[2])); print(part_facts(m, float(sys.argv[3]), float(sys.argv[4]))); return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--words", help="words.json from transcribe.py"); ap.add_argument("--out", default=None, help="output dir (default: <video dir>/../analysis or ./analysis)")
    ap.add_argument("--sheets-fps", type=int, default=4)
    a = ap.parse_args()
    words = json.load(open(a.words)) if a.words else []
    if isinstance(words, dict):
        words = words.get("words", [])
    words = [x for x in words if x.get("text") and x.get("type", "word") == "word"]
    out_dir = Path(a.out) if a.out else Path("analysis")
    r = measure(a.video, words, out_dir, a.sheets_fps)
    print(json.dumps(r, indent=2)); print(open(r["report"]).read())


if __name__ == "__main__":
    main()
