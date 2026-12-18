"""Final-export evidence must find brief defects and refuse stale inputs."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'helpers'))
import review
import timeline_view
from _common import TaketwoError


def write(path, value):
    path.write_text(json.dumps(value))
    return str(path)


@pytest.fixture
def clip(tmp_path):
    path = tmp_path / 'one-frame.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i',
                    'color=black:s=90x160:r=30:d=2', '-vf',
                    "drawbox=color=white:t=fill:enable='eq(n,31)'", '-c:v', 'libx264',
                    '-pix_fmt', 'yuv420p', str(path)], check=True)
    return path


def test_exact_frame_exposes_glitch_seconds_samples_miss(clip, tmp_path):
    events = write(tmp_path / 'events.json', {'events': [{'name': 'insert', 'at': 31/30}]})
    clock = review.frame_clock(str(clip))
    plan = review.event_plan(2, 30, events_path=events, frame_times=clock)
    extracted = review.boundary_frames(str(clip), plan['frame_indices'], tmp_path/'frames', 30, clock)
    means = {f['index']: np.asarray(Image.open(f['file'])).mean() for f in extracted}
    assert means[31] > 245 and means[30] < 5 and means[32] < 5
    for t in (0, 1):
        still = review._frame(str(clip), t, tmp_path/f'second-{t}.png')
        assert np.asarray(Image.open(still)).mean() < 5
    assert plan['events'][-1]['frame_indices'] == [58, 59]


def test_edl_uses_retimed_overlap_and_caption_windows(tmp_path, monkeypatch):
    import compose
    monkeypatch.setattr(compose, 'ffprobe', lambda *a: {'duration': 4})
    write(tmp_path/'words.json', {'words': [{'text':'hi', 'start': .6, 'end': .8}]})
    edl = write(tmp_path/'edl.json', {
        'segments': [{'src':'x', 'out':4, 'speed':2},
                     {'src':'x', 'out':2, 'transition':{'seconds':.25}}],
        'layers':[{'at':2.5,'until':3}],
        'captions':{'words':'words.json', 'hold':.1},
        'audio':{'voice':[{'src':'x', 'at':1, 'out':2, 'speed':2}], 'sfx':[{'src':'x', 'at':2.3}]},
        'endcard':{'start':3.3}})
    plan = review.event_plan(3.75, 30, edl_path=edl)
    times = {e['name']:e['at'] for e in plan['events']}
    assert times['segment-1-start'] == 1.75 and times['transition-1-end'] == 2
    assert times['voice-0-end'] == 2 and times['caption-0-end'] == .9
    assert times['endcard-start'] == 3.3 and times['sfx-0-start'] == 2.3
    with pytest.raises(TaketwoError, match='differs'):
        review.event_plan(5, 30, edl_path=edl)


def test_event_windows_merge_without_losing_names_and_real_timebase(tmp_path):
    events = write(tmp_path/'events.json', {'moments':{'a':.2,'b':.24},
                     'sections':[{'name':'hook', 'start':0,'end':.5}]})
    plan = review.event_plan(1, 30, events_path=events,
                             frame_times=[0., .04, .1, .19, .24, .5, .8])
    assert len(plan['windows']) == 2
    assert {'opening','a','b'} <= set(plan['windows'][0]['events'])
    a = next(e for e in plan['events'] if e['name']=='a')
    assert a['frame_indices'] == [2,3,4,5]
    with pytest.raises(TaketwoError, match='timestamps'):
        review.event_plan(1, 30, frame_times=[0,.1,.1])
    write(Path(events), {'events':[{'name':'past end', 'at':1.1}]})
    with pytest.raises(TaketwoError, match='outside'):
        review.event_plan(1,30,events_path=events)


def test_dialogue_must_belong_to_export_and_keep_hash(tmp_path):
    video=tmp_path/'video.mp4'; video.write_bytes(b'final')
    stem=tmp_path/'dialogue.wav'; stem.write_bytes(b'voice')
    evidence=write(tmp_path/'compose.json', {'video_sha256':review.fingerprint(video),
                     'audio':{'dialogue':{'file':'dialogue.wav','sha256':review.fingerprint(stem)}}})
    assert review.checked_dialogue(video,evidence)==str(stem)
    stem.write_bytes(b'changed')
    with pytest.raises(TaketwoError,match='dialogue evidence'):
        review.checked_dialogue(video,evidence)
    video.write_bytes(b'other cut')
    with pytest.raises(TaketwoError,match='different or changed'):
        review.checked_dialogue(video,evidence)


def test_full_review_local_boundaries_and_ending_timeline(clip,tmp_path,monkeypatch):
    import transcribe
    monkeypatch.setattr(transcribe, 'transcribe', lambda *a,**k: pytest.fail('No paid call'))
    events=write(tmp_path/'events.json', {'moments':{'glitch':31/30}})
    result=review.review(str(clip),tmp_path/'review',events=events)
    evidence=json.loads(Path(result['evidence']).read_text())
    assert evidence['inspection']['audio']=='not recorded'
    assert any(f['index']==31 for f in result['boundary_plan']['frames'])
    assert all(Path(w['timeline']).is_file() for w in result['windows'])


def test_timeline_decoder_errors_never_become_blank_success(clip,tmp_path,monkeypatch):
    monkeypatch.setattr(timeline_view, 'sample_frames', lambda *a:[(0, 0)])
    monkeypatch.setattr(timeline_view.subprocess, 'run', lambda *a,**k: subprocess.CompletedProcess(a,1,b'',b'decode failed'))
    with pytest.raises(TaketwoError,match='decode failed'):
        timeline_view.frames(str(clip),0,1,1,str(tmp_path))


def test_export_mutation_cannot_get_success_manifest(clip,tmp_path,monkeypatch):
    import measure
    original=measure.measure
    def changed(*a,**k):
        result=original(*a,**k)
        with clip.open('ab') as f:
            f.write(b'changed after reading')
        return result
    monkeypatch.setattr(measure,'measure',changed)
    with pytest.raises(TaketwoError,match='export changed'):
        review.review(str(clip),tmp_path/'changed-review')
    assert not (tmp_path/'changed-review/evidence.json').exists()


def test_valid_edl_export_truncation_is_recorded_not_rewritten(tmp_path,monkeypatch):
    import compose
    monkeypatch.setattr(compose,'ffprobe',lambda *a:{'duration':3})
    write(tmp_path/'words.json',{'words':[{'text':'hello','start':.5,'end':.9}]})
    edl=write(tmp_path/'edit.json',{'duration':1,'segments':[{'src':'x','out':1}]*3,
                   'captions':{'words':'words.json'},
                   'audio':{'voice':[{'src':'x','at':0}]}})
    original=Path(edl).read_bytes()
    plan=review.event_plan(1,30,edl_path=edl)
    outside={e['name']:e['at'] for e in plan['outside_export']}
    assert outside['caption-0-end']==1.35
    assert outside['segment-2-start']==2 and outside['voice-0-end']==3
    assert all(e['at']<=1 for e in plan['events'])
    assert Path(edl).read_bytes()==original


def test_concat_picture_boundaries_follow_per_segment_rounding(tmp_path,monkeypatch):
    import compose
    monkeypatch.setattr(compose,'ffprobe',lambda *a:{'duration':1})
    edl=write(tmp_path/'edit.json',{'segments':[{'src':'x','out':.31}]*10})
    plan=review.event_plan(3.1,30,edl_path=edl)
    byname={e['name']:e for e in plan['events']}
    assert abs(byname['segment-9-start']['at']-2.7)<1e-9
    assert 81 in byname['segment-9-start']['frame_indices']
    assert abs(byname['segment-9-audio-start']['at']-2.79)<1e-9


def test_timeline_vfr_last_frame_uses_decoded_pts(monkeypatch):
    monkeypatch.setattr(timeline_view,'frame_clock',lambda *a:[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1,1.01,1.02,1.03,1.04,1.05,1.06,1.07,1.08,1.09])
    assert timeline_view.sample_frames('vfr.mp4',1.095,1.1,6)==[(19,1.09)]*6
