"""Measured two-pass FFmpeg loudness finishing, used by compose's verified cache.

measure_loudnorm returns first-pass inputs, not a promise about an encoded export.
master_filter refuses missing/nonfinite measurements. Digital silence is preserved;
a signal below the loudness gate is reported as unmeasurable, never a verified master.
"""
from __future__ import annotations

import json
import math
import subprocess

from _common import TaketwoError

DEFAULT_TARGET = {'I': -14, 'TP': -1, 'LRA': 11}


def target_values(target=None):
    target = DEFAULT_TARGET if target is None else target
    limits = {'I': (-70, -5), 'TP': (-9, 0), 'LRA': (1, 50)}
    values = {}
    for key, (lo, hi) in limits.items():
        value = float(target.get(key, DEFAULT_TARGET[key]))
        if not math.isfinite(value) or not lo <= value <= hi:
            raise TaketwoError(f'loudnorm {key} must be finite and between {lo} and {hi}')
        values[key] = value
    return values


def measure_loudnorm(src, target=None):
    target = target_values(target)
    filt = 'loudnorm=' + ':'.join(f'{k}={v}' for k, v in target.items()) + ':print_format=json'
    proc = subprocess.run(['ffmpeg', '-nostdin', '-v', 'info', '-i', str(src),
                           '-map', '0:a:0', '-af', filt, '-f', 'null', '-'],
                          capture_output=True, text=True)
    if proc.returncode:
        raise TaketwoError(f'loudness measurement failed: {proc.stderr[-1500:]}')
    try:
        # ffmpeg 7 prints a final progress line after loudnorm's JSON; parse only the object.
        raw, _ = json.JSONDecoder().raw_decode(proc.stderr[proc.stderr.rfind('{'):])
        keys = ('input_i', 'input_tp', 'input_lra', 'input_thresh', 'target_offset')
        values = {k: float(raw[k]) for k in keys}
    except (ValueError, KeyError, TypeError) as exc:
        raise TaketwoError('loudness measurement missing required first-pass fields') from exc
    if values['input_i'] == -math.inf and values['input_tp'] == -math.inf:
        status = 'silent'
    elif not all(math.isfinite(v) for v in values.values()):
        raise TaketwoError('loudness measurement is nonfinite for a non-silent signal; cannot verify mastering')
    else:
        status = 'measured'
    return {'status': status, 'target': target,
            'input': {k: v if math.isfinite(v) else None for k, v in values.items()}}


def master_filter(measurement):
    if measurement['status'] == 'silent':
        return 'anull'
    if measurement['status'] != 'measured':
        raise TaketwoError('mastering needs a successful first-pass measurement')
    values = measurement['input']
    mapping = {'input_i': 'measured_I', 'input_tp': 'measured_TP', 'input_lra': 'measured_LRA',
               'input_thresh': 'measured_thresh', 'target_offset': 'offset'}
    if any(k not in values or values[k] is None or not math.isfinite(float(values[k])) for k in mapping):
        raise TaketwoError('mastering needs finite first-pass measurements')
    options = [f'{k}={v}' for k, v in target_values(measurement['target']).items()]
    options += [f'{name}={values[k]}' for k, name in mapping.items()]
    return 'loudnorm=' + ':'.join(options) + ':linear=true'


def delivery_check(measurement, enabled=True):
    """Explicit encoded-output checks, independent of first-pass success."""
    if not enabled:
        return {'status': 'not_requested'}
    if measurement['status'] == 'silent':
        return {'status': 'silent', 'reason': 'Integrated loudness target does not apply to digital silence.'}
    values, target = measurement['input'], measurement['target']
    checks = {'integrated': abs(values['input_i'] - target['I']) <= .5,
              'true_peak': values['input_tp'] <= target['TP'] + .1}
    return {'status': 'within_tolerance' if all(checks.values()) else 'outside_tolerance',
            'checks': checks, 'tolerance': {'integrated_lu': .5, 'true_peak_db': .1},
            'reason': 'Loudness range is a processing target, not an exact delivery equality.'}


def soundtrack_residual(raw_mix, dialogue, output):
    """Subtract matched pre-master float PCM; this is not source separation.

    Only authored beds/music/SFX are recovered. Source music in camera dialogue
    stays in dialogue. Float summation roundoff can leave tiny residual samples.
    Mismatched rates, channel layouts or sample counts are refused, never retimed.
    """
    from pathlib import Path
    import numpy as np

    if Path(output).resolve() in (Path(raw_mix).resolve(), Path(dialogue).resolve()):
        raise TaketwoError('soundtrack output must not overwrite its PCM inputs')

    def read(path):
        probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0',
                                '-show_entries', 'stream=codec_name,sample_rate,channels,channel_layout',
                                '-of', 'json', str(path)], capture_output=True, text=True, check=True)
        info = json.loads(probe.stdout)['streams'][0]
        if info['codec_name'] != 'pcm_f32le':
            raise TaketwoError('soundtrack subtraction requires pre-master pcm_f32le inputs')
        signature = (int(info['sample_rate']), int(info['channels']), info.get('channel_layout'))
        decoded = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(path),
                                  '-map', '0:a:0', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        samples = np.frombuffer(decoded, dtype='<f4').reshape(-1, signature[1])
        if not len(samples) or not np.isfinite(samples).all():
            raise TaketwoError('soundtrack subtraction needs nonempty finite PCM samples')
        return signature, samples

    signature, mix = read(raw_mix)
    dialogue_signature, voice = read(dialogue)
    if signature != dialogue_signature or mix.shape != voice.shape:
        raise TaketwoError('soundtrack subtraction requires identical sample rates, channels, layouts and frame counts')
    residual = (mix.astype(np.float64) - voice.astype(np.float64)).astype('<f4')
    if not np.isfinite(residual).all():
        raise TaketwoError('soundtrack subtraction produced nonfinite PCM samples')
    rate, channels, layout = signature
    cmd = ['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(rate), '-ac', str(channels)]
    if layout:
        cmd += ['-channel_layout', layout]
    subprocess.run(cmd + ['-i', '-', '-c:a', 'pcm_f32le', str(output)], input=residual.tobytes(), check=True)
