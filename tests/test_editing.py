"""Timeline and media regressions for reusable intros and honest review evidence."""
import copy
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
from _common import TaketwoError, ffprobe
from compose import compose, seg_duration, validate
from variants import with_hook
import review


@pytest.fixture
def media(tmp_path):
    for name, color, duration, freq in [('body', 'blue', 5, 440), ('hook', 'yellow', 2, 880)]:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c={color}:s=180x320:r=30:d={duration}',
                        '-f', 'lavfi', '-i', f'sine=frequency={freq}:duration={duration}', '-c:v', 'libx264',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', str(tmp_path / f'{name}.mp4')], check=True)
    return tmp_path


def words(path, content):
    path.write_text(json.dumps({'words': [{'text': text, 'start': a, 'end': b} for text, a, b in content]}))
    return path.name


def test_chroma_preview_delivers_portrait_720p(media):
    from chroma import over
    from PIL import Image
    background = media / 'background.png'
    Image.new('RGB', (320, 180), 'red').save(background)
    output = over(str(media / 'hook.mp4'), str(background), media / 'key-preview.mp4', .5, 'bottom-right', 40)
    info = ffprobe(output)
    assert (info['width'], info['height'], info['fps']) == (720, 1280, 30)
    assert info['has_audio'] and abs(info['duration'] - 2) < .1


def test_ducked_music_continues_after_voice_ends(media):
    edl = {'size': [180, 320], 'fps': 30,
           'segments': [{'src': 'body.mp4', 'out': 2, 'audio': 'mute'}],
           'audio': {'loudnorm': None, 'voice': [{'src': 'hook.mp4', 'out': .5}],
                     'music': {'src': 'body.mp4', 'gain_db': -12, 'duck': True,
                               'duck_params': {'ratio': 1}, 'flatten': False, 'fade_in': 0, 'fade_out': .1}}}
    path = media / 'music-tail.json'
    path.write_text(json.dumps(edl))
    compose(path, media / 'music-tail.mp4')
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', '1.2', '-i', str(media / 'music-tail.mp4'),
                                   '-t', '0.3', '-vn', '-ar', '8000', '-ac', '1', '-f', 'f32le', '-'])
    signal = np.frombuffer(raw, dtype=np.float32)
    assert np.sqrt(np.mean(signal ** 2)) > .005
    hz = np.fft.rfftfreq(len(signal), 1/8000)[np.abs(np.fft.rfft(signal)).argmax()]
    assert abs(hz - 440) < 5


def test_replace_inside_continuous_take_preserves_body_and_retimes_every_track(media):
    words(media/'old.json', [('old', .1, .5), ('body', 3.2, 3.5), ('close', 4.1, 4.4)])
    words(media/'new.json', [('new', .4, .8)])
    edl = {'duration': 5, 'segments': [{'src': 'body.mp4', 'in': 0, 'out': 5, 'punch': [{'at': 4, 'scale': 1.1}]}],
           'captions': {'words': 'old.json', 'exclude': [[0, .2], [3.8, 4.6]]},
           'overlays': [{'kind': 'super', 'at': 0, 'until': 3, 'lines': ['old']}, {'kind': 'stamp', 'at': 3.5, 'until': 4, 'text': 'body'}],
           'layers': [{'src': 'body.mp4', 'at': 2, 'until': 4, 'in': 0, 'scope': 'body'}],
           'audio': {'voice': [{'src': 'body.mp4', 'at': 0, 'scope': 'body'}], 'sfx': [{'src': 'hook.mp4', 'at': 0, 'scope': 'hook'}]},
           'watermark': {'dark_from': 4}, 'endcard': {'start': 4.5}}
    original = copy.deepcopy(edl)
    result = with_hook(edl, media, {'src': 'hook.mp4', 'replace_until': 3, 'in': .2, 'out': 1.2, 'speed': 2, 'words': 'new.json'}, media/'merged.json')
    assert edl == original
    assert result['duration'] == 2.5
    assert result['segments'][1]['in'] == 3
    assert result['segments'][1]['punch'][0]['at'] == 1
    assert result['overlays'][0]['at'] == 1 and len(result['overlays']) == 1
    assert result['layers'][0]['in'] == 1 and result['layers'][0]['at'] == .5
    assert result['audio']['voice'][0]['in'] == 3 and result['audio']['voice'][0]['at'] == .5
    assert result['audio']['sfx'] == []
    assert result['captions']['exclude'] == [[1.3, 2.1]]
    assert result['watermark']['dark_from'] == 1.5 and result['endcard']['start'] == 2
    ws = json.loads((media/'merged.json').read_text())['words']
    assert [w['text'] for w in ws] == ['new', 'body', 'close']
    assert ws[0]['start'] == .1 and ws[1]['start'] == .7


def test_ambiguous_crossing_cue_and_midword_cuts_refuse(media):
    edl = {'segments': [{'src': 'body.mp4'}], 'images': [{'src': 'unused.png', 'at': 2, 'until': 4}]}
    with pytest.raises(TaketwoError, match='crosses hook boundary'):
        with_hook(edl, media, {'src': 'hook.mp4', 'replace_until': 3}, media/'new.json')
    edl.pop('images')
    words(media/'old.json', [('crossing', 2.8, 3.2)])
    edl['captions'] = {'words': 'old.json'}
    with pytest.raises(TaketwoError, match='captioned word'):
        with_hook(edl, media, {'src': 'hook.mp4', 'replace_until': 3}, media/'new.json')


def test_new_intro_does_not_inherit_muted_audio_or_grade(media):
    edl = {'segments': [{'src': 'body.mp4', 'out': 3, 'audio': 'mute', 'grade': 'warm_cinematic'}, {'src': 'body.mp4', 'in': 3}]}
    result = with_hook(edl, media, {'src': 'hook.mp4'}, media/'new.json')
    assert result['segments'][0].get('audio', 'clip') == 'clip'
    assert 'grade' not in result['segments'][0]


def test_invalid_trim_is_refused_instead_of_silently_clamped(media):
    with pytest.raises(TaketwoError):
        seg_duration({'src': 'body.mp4', 'out': 8}, media)
    (media/'invalid.json').write_text(json.dumps({'segments': [{'src': 'body.mp4', 'speed': 0}]}))
    assert not validate(media/'invalid.json')['ok']


def test_simultaneous_captions_allow_separate_positions_but_not_same_rail(media):
    path = media/'captions.json'
    edl = {'segments': [{'src': 'body.mp4'}], 'overlays': [
        {'kind': 'caption', 'text': 'URL', 'at': 0, 'until': 3, 'position': [540, 420]},
        {'kind': 'caption', 'text': 'Eligibility note', 'at': 1, 'until': 2, 'position': 'low'}]}
    path.write_text(json.dumps(edl))
    assert validate(path)['ok']
    # The longer event also overlaps an event after the shorter one has finished.
    edl['overlays'].append({'kind': 'caption', 'text': 'Collision', 'at': 2.1, 'until': 2.5, 'position': 'safe-top'})
    path.write_text(json.dumps(edl))
    assert any('same position' in e for e in validate(path)['errors'])


def test_named_positions_and_safe_zone_follow_the_logical_canvas(media):
    from compose import Draw
    d = Draw({}, media, 720, 1280)
    assert d.pos('low') == (360, 887)
    assert d.pos([350, 820]) == (350, 820)  # explicit coordinates remain exact
    edl = {'size': [720, 1280], 'canvas': [720, 1280], 'segments': [{'src': 'body.mp4'}],
           'overlays': [{'kind': 'caption', 'text': 'Visible', 'at': 0, 'until': 1, 'position': [360, 240]}]}
    path = media/'safe-zone.json'
    path.write_text(json.dumps(edl))
    assert not validate(path)['warnings']
    edl['overlays'][0]['position'] = [360, 1100]
    path.write_text(json.dumps(edl))
    assert any('safe zone' in w for w in validate(path)['warnings'])


def test_voice_fades_change_the_rendered_audio_envelope(media):
    edl = {'size': [180, 320], 'fps': 30, 'segments': [{'src': 'body.mp4', 'out': 1, 'audio': 'mute'}],
           'audio': {'loudnorm': None, 'voice': [{'src': 'body.mp4', 'out': 1, 'fade_in': .4, 'fade_out': .4}]}}
    path = media/'fade.json'; path.write_text(json.dumps(edl))
    compose(path, media/'fade.mp4')
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(media/'fade.mp4'), '-vn', '-ar', '8000', '-ac', '1', '-f', 'f32le', '-'])
    signal = np.frombuffer(raw, dtype=np.float32)
    def rms(a, b):
        return np.sqrt(np.mean(signal[round(a*8000):round(b*8000)] ** 2))
    middle = rms(.45, .55)
    assert rms(.08, .12) < middle * .4
    assert rms(.88, .92) < middle * .4


@pytest.mark.parametrize('track', ['voice', 'music'])
def test_zero_audio_fades_preserve_the_opening_volume(media, track):
    edl = {'size': [180, 320], 'fps': 30,
           'segments': [{'src': 'body.mp4', 'out': 1.5, 'audio': 'mute'}],
           'audio': {'loudnorm': None, 'voice': [{'src': 'body.mp4', 'out': 1.5,
                                               'fade_in': 0, 'fade_out': 0}]}}
    if track == 'music':
        edl['audio'] = {'loudnorm': None,
                        'music': {'src': 'body.mp4', 'fade_in': 0, 'fade_out': 0,
                                  'gain_db': 0, 'highpass': 0, 'flatten': False, 'duck': False}}
    path = media/'no-fade.json'; path.write_text(json.dumps(edl))
    compose(path, media/'no-fade.mp4')
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(media/'no-fade.mp4'),
                                   '-vn', '-ar', '8000', '-ac', '1', '-f', 'f32le', '-'])
    signal = np.frombuffer(raw, dtype=np.float32)
    opening = np.sqrt(np.mean(signal[400:1200] ** 2))
    middle = np.sqrt(np.mean(signal[8000:8800] ** 2))
    assert .9 < opening / middle < 1.1


def test_normal_speed_preserves_every_audio_sample():
    from compose import tempo_filter
    rng = np.random.default_rng(18)
    signal = (rng.normal(0, .04, 48000 * 3)).astype(np.float32)
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', '48000',
                                   '-ac', '1', '-i', '-', '-af', tempo_filter(1),
                                   '-f', 'f32le', '-'], input=signal.tobytes())
    assert raw == signal.tobytes()


def test_hook_render_keeps_the_body_picture_and_audio(media):
    edl = {'size': [180, 320], 'fps': 30, 'segments': [{'src': 'body.mp4', 'out': 5}], 'audio': {'loudnorm': None}}
    result = with_hook(edl, media, {'src': 'hook.mp4', 'replace_until': 3, 'out': 1}, media/'unused.json')
    (media/'variant.json').write_text(json.dumps(result))
    compose(media/'variant.json', media/'variant.mp4')
    info = ffprobe(media/'variant.mp4')
    assert abs(info['duration'] - 3) < .08
    def pixel(t):
        raw = subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(media/'variant.mp4'),'-frames:v','1','-vf','scale=1:1','-f','rawvideo','-pix_fmt','rgb24','-'])
        return list(raw)
    assert pixel(.5)[0] > 200 and pixel(.5)[2] < 40  # new yellow intro
    assert pixel(1.5)[2] > 200 and pixel(1.5)[0] < 40  # retained blue body
    raw = subprocess.check_output(['ffmpeg','-v','error','-ss','1.3','-i',str(media/'variant.mp4'),'-t','1','-vn','-ar','8000','-ac','1','-f','f32le','-'])
    signal = np.frombuffer(raw, dtype=np.float32)
    hz = np.fft.rfftfreq(len(signal), 1/8000)[np.abs(np.fft.rfft(signal)).argmax()]
    assert abs(hz - 440) < 5  # shared body sound, not old/new hook sound


def test_review_is_local_labels_supplied_words_and_exports_sound(media, monkeypatch):
    import transcribe
    monkeypatch.setattr(transcribe, 'transcribe', lambda *a, **k: pytest.fail('review must not silently buy transcription'))
    words(media/'supplied.json', [('hello', .2, .5)])
    r = review.review(str(media/'hook.mp4'), media/'review', words=str(media/'supplied.json'), windows=[(.5, 1)])
    evidence = json.loads(Path(r['evidence']).read_text())
    assert evidence['inspection']['audio'] == 'not recorded'
    assert evidence['transcript']['origin'].startswith('supplied')
    assert Path(r['audio']).is_file()
    assert ffprobe(r['windows'][0]['video'])['has_audio']
    with __import__('PIL').Image.open(r['frames'][0]['file']) as im:
        assert im.size == (180, 320)
    assert len(evidence['video_sha256']) == 64


def test_review_extraction_failure_does_not_look_like_success(media, monkeypatch):
    monkeypatch.setattr(review.subprocess, 'run', lambda *a, **k: subprocess.CompletedProcess(a, 1, '', 'decoder broke'))
    with pytest.raises(TaketwoError, match='decoder broke'):
        review._frame(str(media/'hook.mp4'), 0, media/'broken.png')


def test_exports_above_720p_refuse_and_legacy_canvas_is_allowed(media):
    e = {'segments': [{'src': 'body.mp4'}], 'size': [1080, 1920]}
    path = media / 'resolution.json'
    path.write_text(json.dumps(e))
    assert any('720x1280' in message for message in validate(path)['errors'])
    e['size'] = [720, 1280]; e['canvas'] = [1080, 1920]
    path.write_text(json.dumps(e))
    assert validate(path)['ok']






def test_semantic_caption_breaks_preserve_editor_phrases():
    from compose import chunk_words
    ws = [{'text': w, 'start': i*.3, 'end': (i+1)*.3, 'break_before': i in (0,4)} for i,w in enumerate('Paid out of pocket for generic prescriptions'.split())]
    assert [c['text'] for c in chunk_words(ws, 20, 'as-is', [])] == ['Paid out of pocket', 'for generic prescriptions']


def test_failed_variant_preparation_is_recorded_and_exits_nonzero(media, monkeypatch):
    import variants
    path = media/'base.json'
    path.write_text(json.dumps({'segments': [{'src': 'body.mp4'}], 'images': [{'src': 'unused.png', 'at': 2, 'until': 4}]}))
    (media/'hooks.json').write_text(json.dumps([{'name': 'new', 'src': 'hook.mp4', 'replace_until': 3}]))
    monkeypatch.setattr(variants, 'compose', lambda *a: {'file': str(a[1])})
    monkeypatch.setattr(sys, 'argv', ['variants', str(path), '--out', str(media/'out'), '--hooks', str(media/'hooks.json')])
    with pytest.raises(SystemExit) as ex:
        variants.main()
    assert ex.value.code == 1
    manifest = json.loads((media/'out/manifest.json').read_text())
    assert 'crosses hook boundary' in manifest[1]['error']
    saved_edl = Path(manifest[0]['edl'])
    original = saved_edl.read_bytes()
    with pytest.raises(SystemExit):
        variants.main()
    again = json.loads((media/'out/manifest.json').read_text())
    assert again[0]['edl'] != str(saved_edl) and saved_edl.read_bytes() == original
    assert len(list((media/'out').glob('manifest-*.json'))) == 2




def test_review_window_cannot_seek_into_audio_tail(media, monkeypatch):
    info = ffprobe(media/'hook.mp4')
    monkeypatch.setattr(review, 'ffprobe', lambda *a: {**info, 'duration': 3, 'video_duration': 2})
    with pytest.raises(TaketwoError, match='video stream'):
        review.review(str(media/'hook.mp4'), media/'review', windows=[(2.1, 2.5)])


def test_measure_decoder_error_is_not_a_clean_report(monkeypatch):
    import measure
    def failed(*args, **kwargs):
        if kwargs.get('check'):
            raise subprocess.CalledProcessError(1, args[0], stderr=b'decoder failed')
        return subprocess.CompletedProcess(args[0], 1, b'', b'decoder failed')
    monkeypatch.setattr(measure.subprocess, 'run', failed)
    with pytest.raises(subprocess.CalledProcessError):
        measure.frames('broken.mp4', 720, 1280, 2)




def test_flash_frames_use_the_same_export_size_as_other_overlays(tmp_path):
    from compose import build_overlay
    from PIL import Image
    folder = tmp_path/'overlay'
    build_overlay({'overlays': [{'kind': 'flash', 'at': .1, 'frames': 1}]}, tmp_path, .3, 1080, 1920, 10, folder, 1/6)
    files = sorted(folder.glob('*.png'))
    assert len(files) == 3
    for path in files:
        with Image.open(path) as im:
            assert im.size == (180, 320)


def test_overlay_covers_the_final_partial_frame(tmp_path):
    from compose import build_overlay
    from PIL import Image
    folder = tmp_path/'overlay'
    count = build_overlay({'overlays': [{'kind': 'tint', 'at': 0, 'until': .24, 'colour': '#00FF00', 'alpha': 255}]},
                          tmp_path, .24, 180, 320, 10, folder)
    assert count == 3
    with Image.open(folder/'f00002.png') as im:
        assert im.getpixel((90, 160)) == (0, 255, 0, 255)


def test_video_layer_holds_until_its_requested_cut(tmp_path):
    # A layer cut between30fps timestamps must not expose the spine early.
    for name, color, duration in [('spine', 'red', 2), ('layer', 'blue', .9)]:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i',
                        f'color=c={color}:s=90x160:r=30:d={duration}', '-an',
                        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(tmp_path/f'{name}.mp4')], check=True)
    path = tmp_path/'edit.json'
    path.write_text(json.dumps({'size': [90, 160], 'canvas': [90, 160], 'fps': 30,
        'segments': [{'src': 'spine.mp4', 'audio': 'mute'}],
        'layers': [{'src': 'layer.mp4', 'at': .55, 'until': 1.45, 'layout': 'full', 'audio': 'mute'}]}))
    out = tmp_path/'out.mp4'
    compose(path, out)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(out), '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    import numpy as np
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 160, 90, 3)
    before, after = frames[43, 80, 45], frames[44, 80, 45]
    assert before[2] > 200 and before[0] < 30  #1.433s: layer
    assert after[0] > 200 and after[2] < 30  #1.467s: spine


def test_variant_keeps_its_caption_source_when_base_is_edited(media, monkeypatch):
    import variants
    words(media/'base.words.json', [('original', .2, .5)])
    path = media/'base.json'
    path.write_text(json.dumps({'segments': [{'src': 'body.mp4'}], 'captions': {'words': 'base.words.json'}}))
    monkeypatch.setattr(variants, 'compose', lambda *a: {'file': str(a[1])})
    monkeypatch.setattr(sys, 'argv', ['variants', str(path), '--out', str(media/'out')])
    variants.main()
    manifest = json.loads((media/'out/manifest.json').read_text())
    edl = json.loads(Path(manifest[0]['edl']).read_text())
    words(media/'base.words.json', [('changed', .2, .5)])
    assert json.loads(Path(edl['captions']['words']).read_text())['words'][0]['text'] == 'original'





def test_voice_conversion_checks_budget_before_request(tmp_path, monkeypatch):
    import voice
    (tmp_path/'brief.md').write_text('budget_usd: 0.001\n')
    monkeypatch.setattr(voice, 'duration_of', lambda p: 10)
    monkeypatch.setattr(voice.requests, 'post', lambda *a, **kw: pytest.fail('paid request must not run'))
    with pytest.raises(TaketwoError, match='budget'):
        voice.sts('source.wav', 'voice-id', tmp_path/'out.wav', True, tmp_path)


def test_caption_hold_never_enters_an_exclude_window():
    from compose import chunk_words
    ws = [{'text': 'if', 'start': 31.61, 'end': 31.65}, {'text': 'you', 'start': 31.69, 'end': 31.75}, {'text': 'qualify.', 'start': 31.81, 'end': 32.25}]
    assert chunk_words(ws, 3, 'lower', [])[-1]['until'] == 32.7                      # plain hold
    assert chunk_words(ws, 3, 'lower', [[32.36, 40.0]])[-1]['until'] == 32.36        # clamped at the window (the end card starts there)
    assert chunk_words(ws, 3, 'lower', [[31.9, 40.0]])[-1]['until'] == 31.9          # a window that starts mid-word still cuts the pill there


def test_validate_warns_when_two_overlays_share_a_band_at_the_same_time(media):
    edl = {'size': [720, 1280], 'canvas': [1080, 1920], 'segments': [{'src': 'body.mp4'}],
           'overlays': [{'kind': 'super', 'lines': ['38 CLAIMS', 'YOU MIGHT QUALIFY FOR'], 'at': 10.56, 'until': 12.17, 'position': 'top'},
                        {'kind': 'image', 'file': 'body.mp4', 'at': 11.27, 'until': 12.17, 'position': [930, 760], 'width': 0.16}]}
    path = media/'band.json'
    path.write_text(json.dumps(edl))
    assert any('share the band' in w for w in validate(path)['warnings'])
    edl['overlays'][0]['until'] = 11.22                                             # no longer on screen together
    path.write_text(json.dumps(edl))
    assert not any('share the band' in w for w in validate(path)['warnings'])
    edl['overlays'][0]['until'] = 12.17; edl['overlays'][1]['position'] = [930, 1180]  # same time, a different band
    path.write_text(json.dumps(edl))
    assert not any('share the band' in w for w in validate(path)['warnings'])


def test_segments_are_exactly_their_arithmetic_length_in_frames(tmp_path):
    # 'short': the picture ends a few frames before the audio (an EDL out taken from the container duration); 'ntsc': a 23.976 fps clip.
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=blue:s=90x160:r=30:d=1.3', '-f', 'lavfi', '-i', 'sine=frequency=440:duration=1.4',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', str(tmp_path/'short.mp4')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=yellow:s=90x160:r=24000/1001:d=4.379', '-an',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(tmp_path/'ntsc.mp4')], check=True)
    path = tmp_path/'edit.json'
    path.write_text(json.dumps({'size': [90, 160], 'canvas': [90, 160], 'fps': 30,
        'segments': [{'src': 'short.mp4', 'out': 1.4, 'audio': 'mute'}, {'src': 'ntsc.mp4', 'out': 4.3, 'audio': 'mute'}]}))
    out = tmp_path/'out.mp4'
    compose(path, out)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(out), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    import numpy as np
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 160, 90, 3)
    assert len(frames) == 42 + 129                       # round(1.4 * 30) + round(4.3 * 30), not 39 + 130
    assert frames[41, 80, 45][2] > 200 and frames[41, 80, 45][0] < 30   # the held last frame of the short clip is still blue
    assert frames[42, 80, 45][0] > 200 and frames[42, 80, 45][2] < 30   # the cut lands on the arithmetic boundary


def test_validate_warns_when_the_picture_ends_well_before_out(tmp_path):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=blue:s=90x160:r=30:d=1.0', '-f', 'lavfi', '-i', 'sine=frequency=440:duration=1.4',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', str(tmp_path/'short.mp4')], check=True)
    path = tmp_path/'edit.json'
    path.write_text(json.dumps({'size': [90, 160], 'canvas': [90, 160], 'segments': [{'src': 'short.mp4', 'out': 1.4}]}))
    assert any('last frame is held' in w for w in validate(path)['warnings'])
    path.write_text(json.dumps({'size': [90, 160], 'canvas': [90, 160], 'segments': [{'src': 'short.mp4', 'out': 1.0}]}))
    assert not any('last frame is held' in w for w in validate(path)['warnings'])


def test_zoom_window_reframes_only_between_its_times(tmp_path):
    # top half blue, bottom half yellow; a 2x window anchored to the top shows only the blue half while it is on
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=blue:s=90x80:r=30:d=2', '-f', 'lavfi', '-i', 'color=c=yellow:s=90x80:r=30:d=2',
                    '-filter_complex', '[0:v][1:v]vstack', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(tmp_path/'stack.mp4')], check=True)
    path = tmp_path/'edit.json'
    path.write_text(json.dumps({'size': [90, 160], 'canvas': [90, 160], 'fps': 30,
        'segments': [{'src': 'stack.mp4', 'audio': 'mute', 'zoom': [{'from': 0.5, 'to': 1.0, 'scale': 2.0, 'anchor': [0.5, 0]}]}]}))
    out = tmp_path/'out.mp4'
    compose(path, out)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(out), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    import numpy as np
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 160, 90, 3)
    assert frames[6, 150, 45][0] > 200 and frames[6, 150, 45][2] < 60      # 0.2 s: bottom row is yellow, no reframe
    assert frames[21, 150, 45][2] > 200 and frames[21, 150, 45][0] < 60     # 0.7 s: the bottom row now shows the blue top half, scaled up
    assert frames[36, 150, 45][0] > 200 and frames[36, 150, 45][2] < 60     # 1.2 s: back to the full frame
    bad = json.loads(path.read_text()); bad['segments'][0]['zoom'][0]['anchor'] = [1.5, 0]
    path.write_text(json.dumps(bad))
    assert any('zoom' in e for e in validate(path)['errors'])


def test_punch_zoom_stays_centred_when_it_starts_mid_segment(tmp_path):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=black:s=90x160:r=30:d=2,drawbox=x=40:y=75:w=10:h=10:c=white:t=fill',
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(tmp_path/'dot.mp4')], check=True)
    path = tmp_path/'edit.json'
    path.write_text(json.dumps({'size': [90, 160], 'canvas': [90, 160], 'fps': 30,
        'segments': [{'src': 'dot.mp4', 'audio': 'mute', 'punch': [{'at': 1.0, 'scale': 1.5, 'width': 0.75}]}]}))
    out = tmp_path/'out.mp4'
    compose(path, out)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(out), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
    import numpy as np
    fr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 160, 90)[30]; ys, xs = np.where(fr > 128)
    assert abs(xs.mean() - 44.5) < 2 and abs(ys.mean() - 79.5) < 2          # top-left anchoring would put it near (67, 120)
    assert xs.max() - xs.min() >= 13                                         # and the dot really is bigger at the peak


def test_zoom_window_honours_its_anchor_mid_segment_and_is_frame_exact(tmp_path):
    # left half blue, right half yellow; a 2x window anchored to the right shows only yellow while it is on, from frame 15 up to but not including frame 30
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=blue:s=45x160:r=30:d=2', '-f', 'lavfi', '-i', 'color=c=yellow:s=45x160:r=30:d=2',
                    '-filter_complex', '[0:v][1:v]hstack', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(tmp_path/'halves.mp4')], check=True)
    path = tmp_path/'edit.json'
    path.write_text(json.dumps({'size': [90, 160], 'canvas': [90, 160], 'fps': 30,
        'segments': [{'src': 'halves.mp4', 'audio': 'mute', 'zoom': [{'from': 0.5, 'to': 1.0, 'scale': 2.0, 'anchor': [1.0, 0.5]}]}]}))
    out = tmp_path/'out.mp4'
    compose(path, out)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(out), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    import numpy as np
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 160, 90, 3)
    yellow = lambda px: px[0] > 200 and px[2] < 60
    blue = lambda px: px[2] > 200 and px[0] < 60
    assert blue(frames[14, 80, 5]) and yellow(frames[14, 80, 85])           # frame 14: full frame
    assert yellow(frames[15, 80, 5]) and yellow(frames[15, 80, 85])         # frame 15: the window starts, right half only (left-anchored would be all blue)
    assert yellow(frames[29, 80, 5])                                        # frame 29: last frame of the window
    assert blue(frames[30, 80, 5]) and yellow(frames[30, 80, 85])           # frame 30 (t = 1.0): the cut frame is not zoomed


def test_layer_round_masks_the_corners_only(tmp_path):
    for name, color in (('spine', 'black'), ('layer', 'white')):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c={color}:s=180x320:r=30:d=1', '-an', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(tmp_path/f'{name}.mp4')], check=True)
    path = tmp_path/'edit.json'
    path.write_text(json.dumps({'size': [180, 320], 'canvas': [180, 320], 'fps': 30, 'segments': [{'src': 'spine.mp4', 'audio': 'mute'}],
        'layers': [{'src': 'layer.mp4', 'at': 0, 'until': 1, 'audio': 'mute', 'layout': {'kind': 'pip', 'x': 20, 'y': 40, 'w': 100, 'h': 160}, 'round': 30}]}))
    out = tmp_path/'out.mp4'
    compose(path, out)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '0.5', '-i', str(out), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True, check=True).stdout
    import numpy as np
    fr = np.frombuffer(raw, dtype=np.uint8).reshape(320, 180)
    assert fr[40 + 2, 20 + 2] < 40          # the corner pixel of the pip shows the black spine
    assert fr[40 + 80, 20 + 50] > 215       # the centre is the white layer
    assert fr[40 + 80, 20 + 1] > 215        # the middle of the left edge is still the layer (only corners are cut)
    assert fr[40 + 1, 20 + 50] > 215        # the middle of the top edge too




def test_validate_warns_when_two_inserts_share_space_and_time(media):
    edl = {'size': [720, 1280], 'canvas': [1080, 1920], 'segments': [{'src': 'body.mp4'}],
           'layers': [{'src': 'hook.mp4', 'at': 25.59, 'until': 28.63, 'audio': 'mute', 'layout': {'kind': 'pip', 'x': 300, 'y': 1120, 'w': 480, 'h': 780}}],
           'images': [{'src': 'hook.mp4', 'at': 22.32, 'until': 26.28, 'layout': {'kind': 'pane', 'x': 60, 'y': 1330, 'w': 960, 'h': 424}}]}
    path = media/'inserts.json'
    path.write_text(json.dumps(edl))
    assert any('overlap on screen during 25.59..26.28' in w for w in validate(path)['warnings'])
    edl['images'][0]['until'] = 25.55
    path.write_text(json.dumps(edl))
    assert not any('overlap on screen' in w for w in validate(path)['warnings'])
    edl['images'][0]['until'] = 26.28; edl['images'][0]['layout']['y'] = 200; edl['images'][0]['layout']['h'] = 400   # same time, no shared space
    path.write_text(json.dumps(edl))
    assert not any('overlap on screen' in w for w in validate(path)['warnings'])


def test_layer_window_lands_on_exact_frames(tmp_path):
    """A layer covers exactly the output frames in [at, until), fractional or frame-aligned, short clip or not (2026-09-25: the
    old enable-based window came out a frame early or late depending on ffmpeg's read-ahead; the window is now the stream's extent)."""
    import math, numpy as np
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=720x1280:r=30:d=2.2", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(tmp_path / "black.mp4")], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=red:s=720x1280:r=30:d=0.4", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(tmp_path / "red.mp4")], check=True)
    # a fractional window on a clip shorter than the window (the last picture is held), and a frame-aligned one
    layers = [{"src": "red.mp4", "at": 0.51, "until": 1.02, "in": 0, "fit": "cover", "audio": "mute", "layout": {"kind": "pane", "x": 0, "y": 0, "w": 540, "h": 300}},
              {"src": "red.mp4", "at": 1.5, "until": 1.7, "in": 0, "fit": "cover", "audio": "mute", "layout": {"kind": "pane", "x": 0, "y": 1620, "w": 540, "h": 300}}]
    edl = {"size": [720, 1280], "fps": 30, "segments": [{"src": "black.mp4", "in": 0, "out": 2.0, "audio": "mute"}], "layers": layers, "overlays": [], "audio": {}}
    (tmp_path / "edl.json").write_text(json.dumps(edl))
    compose(tmp_path / "edl.json", tmp_path / "out.mp4")
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(tmp_path / "out.mp4"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 1280, 720, 3)
    top = [int(fr[i][40:160, 40:320, 0].mean() > 128) for i in range(60)]
    bottom = [int(fr[i][1120:1240, 40:320, 0].mean() > 128) for i in range(60)]
    first, last = math.ceil(0.51 * 30 - 1e-4), math.ceil(1.02 * 30 - 1e-4) - 1        # frames 16 .. 30
    assert [i for i, v in enumerate(top) if v] == list(range(first, last + 1)), (first, last, top)
    assert [i for i, v in enumerate(bottom) if v] == list(range(45, 51)), bottom                # 1.5 .. 1.7 = frames 45 .. 50


def test_validate_refuses_audio_cuts_inside_sound(tmp_path):
    """A recognizer ended "$2,500." 0.6 s early and a presenter cut chopped "dollars" (2026-10-14, recurred across sessions)."""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=blue:s=90x160:r=30:d=3', '-an', '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p', str(tmp_path/'v.mp4')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'sine=frequency=220:duration=1.0', '-f', 'lavfi', '-i',
                    'anullsrc=r=44100:cl=mono:d=0.6', '-f', 'lavfi', '-i', 'sine=frequency=220:duration=1.0', '-filter_complex',
                    '[0][1][2]concat=n=3:v=0:a=1', '-ar', '44100', str(tmp_path/'vo.wav')], check=True)   # sound 0-1.0, pause 1.0-1.6, sound 1.6-2.6

    def check(voice):
        (tmp_path/'e.json').write_text(json.dumps({'segments': [{'src': 'v.mp4', 'in': 0, 'out': 3, 'audio': 'mute'}],
                                                    'audio': {'voice': voice}}))
        return validate(tmp_path/'e.json')['errors']
    assert any('inside a word' in e for e in check([{'src': 'vo.wav', 'at': 0, 'in': 0, 'out': 0.5}]))
    assert not check([{'src': 'vo.wav', 'at': 0, 'in': 0, 'out': 1.3}])
    assert any('mid-word' in e for e in check([{'src': 'vo.wav', 'at': 0, 'in': 2.0}]))
    assert not check([{'src': 'vo.wav', 'at': 0, 'in': 1.3}])
    assert not check([{'src': 'vo.wav', 'at': 0, 'in': 0, 'out': 0.5, 'cut_through_sound': 'deliberate interruption'}])
    split = [{'src': 'vo.wav', 'at': 0, 'in': 0, 'out': 0.5}, {'src': 'vo.wav', 'at': 0.5, 'in': 0.5}]
    assert any('fades that dip' in e for e in check(split))
    assert not check([dict(split[0], fade_out=0), dict(split[1], fade_in=0)])


def test_delayed_voice_from_opus_in_mp4_starts_at_its_time(tmp_path):
    """ffmpeg 7's adelay on an Opus-in-MP4 source kept a timestamp offset that a later apad/atrim discarded: a voice placed at
    4.8 s played from 0 s (archival clip in a news-style ad, 2026-10-14). Every delayed chain is retimed."""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=blue:s=90x160:r=30:d=4', '-an', '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p', str(tmp_path/'v.mp4')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=red:s=90x160:r=30:d=3', '-f', 'lavfi', '-i',
                    'sine=frequency=330:duration=3', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'libopus', '-shortest',
                    str(tmp_path/'opus.mp4')], check=True)
    (tmp_path/'e.json').write_text(json.dumps({'segments': [{'src': 'v.mp4', 'in': 0, 'out': 4, 'audio': 'mute'}],
                                               'audio': {'voice': [{'src': 'opus.mp4', 'at': 2.0, 'in': 0.5, 'out': 1.5}], 'loudnorm': None}}))
    compose(tmp_path/'e.json', tmp_path/'o.mp4')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(tmp_path/'o.mp4'), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    first = next(i / 100 for i in range(len(x) // 160) if np.sqrt(np.mean(x[i * 160:(i + 1) * 160] ** 2)) > 0.01)
    assert abs(first - 2.0) < 0.06, first


def test_motion_check_flags_whole_pixel_steps_and_passes_subpixel_motion(tmp_path):
    """A slow pan rounded to whole pixels shuddered in three news-style ads (2026-10-14); the same pan resampled sub-pixel is smooth."""
    import cv2
    from motion import measure
    rng = np.random.default_rng(3)
    tex = cv2.GaussianBlur((rng.random((700, 420)) * 255).astype(np.float32), (0, 0), 1.5)
    tex = (tex - tex.mean()) * (60 / tex.std()) + 128                       # photographic-strength texture
    for name, rounding in (('stepped', True), ('smooth', False)):
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', '360x640', '-r', '30', '-i', '-',
                                '-c:v', 'libx264', '-crf', '10', '-pix_fmt', 'yuv420p', str(tmp_path/f'{name}.mp4')], stdin=subprocess.PIPE)
        for i in range(60):
            dx = 0.35 * i
            dx = float(round(dx)) if rounding else dx
            m = np.float32([[1, 0, -dx], [0, 1, 0]])
            enc.stdin.write(np.clip(cv2.warpAffine(tex, m, (360, 640), flags=cv2.INTER_CUBIC), 0, 255).astype(np.uint8).tobytes())
        enc.stdin.close(); enc.wait()
    assert measure(str(tmp_path/'stepped.mp4'), 0, 2.0)['verdict'] == 'check'
    assert measure(str(tmp_path/'smooth.mp4'), 0, 2.0)['verdict'] == 'smooth'
