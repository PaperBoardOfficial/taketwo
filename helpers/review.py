"""Build evidence for reviewing the actual export. This does not grade or approve it.

    scripts/taketwo run review out/final.mp4 --out check/review --words edit/words.json
    scripts/taketwo run review out/final.mp4 --out check/detail --window 2:4 --window 9:10
    scripts/taketwo run review out/final.mp4 --out check/review --source source/ad.mp4 --transcribe --project .
    scripts/taketwo run review out/final.mp4 --out check/review --edl edit.json --events moments.json --audio-evidence compose-result.json

Local and free by default. --transcribe explicitly opts into the existing paid/cached
Whisper transcription helper. Supplied --words are labelled as supplied, not as an independent
transcription of the export. Failed extraction or measurement stops with an error.

Writes timestamped sheets, individual full-resolution frames (every second plus the
first and last decoded frame), audio.wav, measure.json, evidence.json and review.md.
Each --window START:END also produces a playable excerpt with sound and four frames
per second for inspecting lips, hands, cuts and caption changes. Open the original
video with sound as well: sampled frames and ASR cannot establish motion/audio quality.
--edl/--events additionally derive boundary windows and exact adjacent frames. Events
accept existing moments.py JSON or named {events:[{name,at}],sections:[{name,start,end}]}.
--audio-evidence verifies the compose result's final-file and dialogue hashes before
using its aligned dialogue and added-soundtrack stems. Measurements never certify
pronunciation or taste.
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import TaketwoError, ffprobe  # noqa: E402
from timeline_view import frame_clock  # noqa: E402


def _run(args: list[str]) -> None:
    result = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], capture_output=True, text=True)
    if result.returncode:
        raise TaketwoError(f"review extraction failed: {result.stderr[-1500:]}")


def fingerprint(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _last_time(info: dict) -> float:
    return max(0.0, info.get("video_duration", info["duration"]) - 1 / (info["fps"] or 30) - 0.00001)


def _frame(video: str, at: float, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    _run(["-i", video, "-ss", f"{at:.6f}", "-frames:v", "1", str(path)])
    if not path.exists():
        raise TaketwoError(f"no decoded frame at {at:.3f}s in {video}")
    return path


def _sheet(frames: list[dict], out: Path, cols: int = 4, w: int = 270, h: int = 480) -> Path:
    canvas = Image.new("RGB", (cols * w, math.ceil(len(frames) / cols) * (h + 28)), "#151719")
    draw = ImageDraw.Draw(canvas)
    try:
        fnt = ImageFont.truetype("DejaVuSans.ttf", 17)
    except OSError:
        fnt = ImageFont.load_default()
    for i, item in enumerate(frames):
        x, y = (i % cols) * w, (i // cols) * (h + 28)
        with Image.open(item["file"]) as im:
            thumb = ImageOps.contain(im.convert("RGB"), (w, h))
            canvas.paste(thumb, (x + (w - thumb.width) // 2, y + (h - thumb.height) // 2))
        draw.text((x + 8, y + h + 4), f'{item["at"]:.3f} s', font=fnt, fill="white")
    canvas.save(out)
    return out


def sheet(video: str, out: Path, frames: int = 12, cols: int = 4, w: int = 270, h: int = 480) -> Path:
    """Compatibility entrypoint; labelled samples include both ends."""
    last = _last_time(ffprobe(video))
    items = []
    for i in range(frames):
        at = last * i / max(1, frames - 1)
        p = _frame(video, at, out.parent / (out.stem + "-frames") / f"{i:04d}.png")
        items.append({"at": at, "file": str(p)})
    return _sheet(items, out, cols, w, h)


def parse_window(value: str) -> tuple[float, float]:
    try:
        a, b = map(float, value.split(":"))
        if not (math.isfinite(a) and math.isfinite(b) and 0 <= a < b):
            raise ValueError
        return a, b
    except ValueError:
        raise TaketwoError(f"window must be START:END with 0 <= START < END: {value}")


def event_plan(duration: float, fps: float, edl_path: str | None = None,
               events_path: str | None = None, radius: float = 0.35,
               frame_times: list[float] | None = None) -> dict:
    """Resolve final-timeline events, preserving names and exact boundary frames.

    Extra input accepts moments.py JSON or {events:[{name,at,kind}],sections:[...] }.
    These are supplied edit timings, never independent detection of a cut.
    """
    from compose import seg_duration, chunk_words
    if not all(math.isfinite(v) and v > 0 for v in (duration, fps, radius)):
        raise TaketwoError('review duration, fps and window radius must be finite and positive')
    events = []; sections = []; origins = []; outside = []
    def add(name, at, kind, edl_event=False):
        at = float(at)
        if not math.isfinite(at) or at < 0:
            raise TaketwoError(f'review event {name} at {at} is outside 0..{duration}')
        if at > duration + 1e-6:
            if edl_event:
                outside.append({'name': str(name), 'at': at, 'kind': kind,
                                'reason': 'EDL event beyond delivered extent; not visible in this export'})
                return
            raise TaketwoError(f'review event {name} at {at} is outside 0..{duration}')
        events.append({'name': str(name), 'at': min(at, duration), 'kind': kind})
    add('opening', 0, 'extent'); add('ending', duration, 'extent')
    if edl_path:
        path = Path(edl_path).resolve(); edl = json.loads(path.read_text()); base = path.parent
        origins.append(str(path)); t = 0.0; picture_t = 0.0
        concat = not any(float((s.get('transition') or {}).get('seconds', 0)) for s in (edl.get('segments') or [])[1:])
        render_fps = int(edl.get('fps') or 30)
        if render_fps <= 0:
            raise TaketwoError('EDL fps must be positive')
        for i, s in enumerate(edl.get('segments') or []):
            d = seg_duration(s, base); transition = float((s.get('transition') or {}).get('seconds', 0)) if i else 0
            if not math.isfinite(transition) or transition < 0 or transition >= d or (i and transition >= prior_d):
                raise TaketwoError(f'segment {i} has an impossible review transition')
            t -= transition
            add(f'segment-{i}-start', picture_t if concat else t, 'picture', True)
            if transition: add(f'transition-{i}-end', t + transition, 'picture', True)
            if s.get('audio', 'clip') == 'clip':
                add(f'segment-{i}-audio-start', t, 'audio', True)
                add(f'segment-{i}-audio-end', t + d, 'audio', True)
            t += d; prior_d = d
            picture_t += max(1, round(d * render_fps)) / render_fps
            add(f'segment-{i}-end', picture_t if concat else t, 'picture', True)
        expected = float(edl.get('duration') or t)
        if not math.isfinite(expected) or abs(expected - duration) > 1 / fps + .001:
            raise TaketwoError(f'EDL duration {expected:.6f} differs from export {duration:.6f}')
        for collection in ('layers', 'images', 'overlays'):
            for i, obj in enumerate(edl.get(collection) or []):
                if 'at' not in obj: continue
                add(f'{collection}-{i}-start', obj['at'], 'visual', True)
                end = obj.get('until')
                if end is None and obj.get('kind') == 'flash': end = float(obj['at']) + float(obj.get('frames', 3)) / fps
                if end is not None: add(f'{collection}-{i}-end', end, 'visual', True)
        cap = edl.get('captions') or {}
        if cap.get('words'):
            wp = base / cap['words']; j = json.loads(wp.read_text()); origins.append(str(wp.resolve()))
            words = j['words'] if isinstance(j, dict) else j
            chunks = chunk_words(words, int(cap.get('chunk') or 3), cap.get('case', 'as-is'), cap.get('exclude') or [], float(cap.get('gap', .6)), float(cap.get('hold', .45)))
            for i, c in enumerate(chunks):
                add(f'caption-{i}-start', c['start'], 'caption', True)
                add(f'caption-{i}-end', c['until'], 'caption', True)
        for i, s in enumerate((edl.get('audio') or {}).get('voice') or []):
            at = float(s.get('at', 0)); add(f'voice-{i}-start', at, 'audio', True)
            add(f'voice-{i}-end', at + seg_duration(s, base), 'audio', True)
        for i, s in enumerate((edl.get('audio') or {}).get('sfx') or []):
            add(f'sfx-{i}-start', s.get('at', 0), 'audio', True)
        if (edl.get('endcard') or {}).get('start') is not None:
            add('endcard-start', edl['endcard']['start'], 'visual', True)
        if (edl.get('watermark') or {}).get('dark_from') is not None:
            add('watermark-change', edl['watermark']['dark_from'], 'visual', True)
    if events_path:
        path = Path(events_path).resolve(); extra = json.loads(path.read_text()); origins.append(str(path))
        for name, at in extra.get('moments', {}).items(): add(name, at, 'authored')
        for name, pair in extra.get('selections', {}).items():
            if len(pair) != 2 or float(pair[1]) <= float(pair[0]): raise TaketwoError(f'invalid selection {name}')
            add(name + '-start', pair[0], 'authored'); add(name + '-end', pair[1], 'authored')
        for e in extra.get('events', []): add(e['name'], e['at'], e.get('kind', 'authored'))
        for s in extra.get('sections', []):
            a, b = float(s['start']), float(s['end'])
            if not (math.isfinite(a) and math.isfinite(b) and 0 <= a < b <= duration): raise TaketwoError(f'invalid section {s}')
            sections.append({'name': str(s['name']), 'start': a, 'end': b})
    events.sort(key=lambda e: (e['at'], e['name']))
    if frame_times is not None and (not frame_times or
            any(not math.isfinite(t) or t < 0 or t >= duration for t in frame_times) or
            any(b <= a for a, b in zip(frame_times, frame_times[1:]))):
        raise TaketwoError('decoded frame timestamps must increase within the video extent')
    n_frames = len(frame_times) if frame_times is not None else max(1, int(round(duration * fps)))
    windows = []; indices = set()
    for e in events:
        if frame_times is not None:
            lo = bisect.bisect_right(frame_times, e['at'] + 1e-7) - 1
            hi = bisect.bisect_left(frame_times, e['at'] - 1e-7)
        else:
            lo = math.floor(e['at'] * fps + 1e-7); hi = math.ceil(e['at'] * fps - 1e-7)
        e['frame_indices'] = [n for n in range(lo - 1, hi + 2) if 0 <= n < n_frames]
        indices.update(e['frame_indices'])
        a, b = max(0.0, e['at'] - radius), min(duration, e['at'] + radius)
        if windows and a <= windows[-1]['end']:
            windows[-1]['end'] = max(windows[-1]['end'], b); windows[-1]['events'].append(e['name'])
        else: windows.append({'start': a, 'end': b, 'events': [e['name']]})
    return {'events': events, 'windows': windows, 'frame_indices': sorted(indices), 'sections': sections,
            'inputs': origins, 'outside_export': outside,
            'timing_origin': 'supplied EDL/events, concat frame-rounded and transitions nominal; not detected cuts',
            'frame_rule': ('decoded timestamps surrounding event, including neighbours' if frame_times is not None
                           else 'frames surrounding floor/ceil of event * export fps, including neighbours')}


def boundary_frames(video: str, indices: list[int], out: Path, fps: float,
                    frame_times: list[float] | None = None) -> list[dict]:
    """Decode exact frame indices once, so a one-frame defect is not skipped."""
    if not indices:
        return []
    out.mkdir(parents=True, exist_ok=True)
    import tempfile
    with tempfile.TemporaryDirectory(dir=out) as temp:
        pattern = str(Path(temp) / '%06d.png')
        select = '+'.join(f'eq(n,{n})' for n in indices)
        _run(['-i', video, '-vf', f'select={select.replace(",", chr(92) + ",")}', '-vsync', '0', pattern])
        files = sorted(Path(temp).glob('*.png'))
        if len(files) != len(indices):
            raise TaketwoError(f'expected {len(indices)} boundary frames, decoded {len(files)}')
        result = []
        for n, file in zip(indices, files):
            dest = out / f'frame-{n:06d}.png'; file.replace(dest)
            result.append({'index': n, 'at': frame_times[n] if frame_times is not None else n / fps,
                           'file': str(dest.resolve())})
        return result


def checked_audio_stem(video: Path, evidence_path: str, kind: str) -> str | None:
    """A stale result or altered stem must not become evidence for this export."""
    p = Path(evidence_path).resolve(); result = json.loads(p.read_text())
    if result.get('video_sha256') != fingerprint(video):
        raise TaketwoError('audio evidence belongs to a different or changed export')
    item = (result.get('audio') or {}).get(kind)
    if not item:
        return None
    path = Path(item['file'])
    if not path.is_absolute(): path = p.parent / path
    if not path.is_file() or fingerprint(path) != item.get('sha256'):
        raise TaketwoError(f'{kind} evidence is missing or changed')
    return str(path.resolve())


def checked_dialogue(video: Path, evidence_path: str) -> str | None:
    return checked_audio_stem(video, evidence_path, 'dialogue')


def edl_audio_spans(edl_path: str, duration: float) -> tuple[list[dict], tuple[float, float] | None]:
    """Effect spans (audio.sfx) and the end card span from an EDL, on the export timeline."""
    from compose import seg_duration
    edl = json.loads(Path(edl_path).read_text()); base = Path(edl_path).resolve().parent
    effects = [{'name': f"sfx-{i} {Path(s['src']).name}", 'start': float(s.get('at', 0)),
                'end': min(duration, float(s.get('at', 0)) + seg_duration(s, base))} for i, s in enumerate((edl.get('audio') or {}).get('sfx') or [])]
    card = None
    if (edl.get('endcard') or {}).get('start') is not None:
        card = (float(edl['endcard']['start']), duration)
    else:
        for o in edl.get('overlays') or []:
            if o.get('kind') == 'custom' and o.get('draw') == 'endcard':
                card = (float(o['at']), float(o.get('until', duration)))
    return effects, card


def level_balance_from_edl(video_path: Path, edl: str, ws: list, duration: float, out: Path, dialogue=None, soundtrack=None) -> Path:
    from measure import level_balance
    effects, card = edl_audio_spans(edl, duration)
    result = level_balance(str(video_path), ws, effects, card, dialogue=dialogue, soundtrack=soundtrack, duration=duration)
    path = out / 'audio-balance.json'; path.write_text(json.dumps(result, indent=2) + '\n')
    return path


def review(video: str, out: Path, source: str | None = None, project: str | None = None,
           words: str | None = None, do_transcribe: bool = False, windows: list | None = None,
           edl: str | None = None, events: str | None = None, audio_evidence: str | None = None) -> dict:
    from measure import measure
    from transcribe import pack, transcribe

    video_path = Path(video).resolve()
    if not video_path.is_file():
        raise TaketwoError(f"{video} does not exist")
    if words and do_transcribe:
        raise TaketwoError("choose supplied --words or --transcribe, not both")
    export_hash = fingerprint(video_path)
    info = ffprobe(video_path)
    if not info["width"] or not info["height"] or info["duration"] <= 0:
        raise TaketwoError("review needs a nonempty video stream")
    picture_duration = info.get("video_duration", info["duration"])
    clock = frame_clock(str(video_path)) if edl or events else None
    automatic = event_plan(picture_duration, info['fps'], edl, events, frame_times=clock) if edl or events else None
    evidence_hash = fingerprint(Path(audio_evidence)) if audio_evidence else None
    dialogue = checked_dialogue(video_path, audio_evidence) if audio_evidence else None
    soundtrack = checked_audio_stem(video_path, audio_evidence, 'soundtrack') if audio_evidence else None
    windows = list(windows or [])
    if automatic:
        windows += [(w['start'], w['end']) for w in automatic['windows']]
        automatic['input_hashes'] = {p: fingerprint(Path(p)) for p in automatic['inputs']}
    for a, b in windows or []:
        if not (math.isfinite(a) and math.isfinite(b) and 0 <= a < b <= picture_duration):
            raise TaketwoError(f"window {a}:{b} is outside the {picture_duration:.3f}s video stream")
    out.mkdir(parents=True, exist_ok=True)
    # Never leave an old successful manifest behind if this rebuild fails.
    evidence_path = out / "evidence.json"
    evidence_path.unlink(missing_ok=True)
    last = _last_time(info)
    times = sorted(set([float(t) for t in range(math.floor(last) + 1)] + [last]))
    frames = [{"at": t, "file": str(_frame(str(video_path), t, out / "frames" / f"{i:04d}.png").resolve())} for i, t in enumerate(times)]
    pages = []
    for start in range(0, len(frames), 12):
        page = out / f"seconds-{start // 12 + 1:02d}.png"
        pages.append(str(_sheet(frames[start:start + 12], page).resolve()))
    _sheet(frames, out / "final-seconds.png", cols=6, w=360, h=640)
    made = {"final_seconds": str((out / "final-seconds.png").resolve()), "video": str(video_path), "frames": frames, "seconds_pages": pages,
            "final_sheet": str(sheet(str(video_path), out / "final-sheet.png").resolve())}
    if automatic:
        automatic['frames'] = boundary_frames(str(video_path), automatic['frame_indices'], out / 'boundaries', info['fps'], clock)
        for start in range(0, len(automatic['frames']), 12):
            _sheet(automatic['frames'][start:start + 12], out / f'boundaries-{start // 12 + 1:02d}.png')
        made['boundary_plan'] = automatic
    if source:
        made["source_sheet"] = str(sheet(source, out / "source-sheet.png").resolve())
        made["source_video"] = str(Path(source).resolve())
    if info["has_audio"]:
        _run(["-i", str(video_path), "-vn", "-c:a", "pcm_s16le", "-ar", "48000", str(out / "audio.wav")])
        made["audio"] = str((out / "audio.wav").resolve())
    excerpts = []
    for i, (a, b) in enumerate(windows or []):
        folder = out / "windows" / f"{i + 1:02d}"
        folder.mkdir(parents=True, exist_ok=True)
        excerpt = folder / "play.mp4"
        _run(["-i", str(video_path), "-ss", str(a), "-t", str(b - a), "-map", "0:v:0", "-map", "0:a:0?",
              "-vf", "scale=w='if(gte(iw,ih),min(iw,1280),min(iw,720))':h='if(gte(iw,ih),min(ih,720),min(ih,1280))':force_original_aspect_ratio=decrease:force_divisible_by=2",
              "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-c:a", "aac", "-movflags", "+faststart", str(excerpt)])
        ts = [a + n / 4 for n in range(math.ceil((b - a) * 4)) if a + n / 4 <= last]
        ts = sorted(set(ts + [min(last, max(a, b - 1 / (info["fps"] or 30) - 0.00001))]))
        detail = [{"at": t, "file": str(_frame(str(video_path), t, folder / f"{n:04d}.png").resolve())} for n, t in enumerate(ts)]
        excerpts.append({"start": a, "end": b, "video": str(excerpt.resolve()), "frames": detail})
    made["windows"] = excerpts
    ws = []
    transcript = {"origin": "not requested", "file": None}
    if do_transcribe:
        words = transcribe(str(video_path), str(out / "final.words.json"), engine="whisper", project=Path(project).resolve() if project else None)
    if words:
        wp = Path(words).resolve()
        data = json.loads(wp.read_text())
        ws = data["words"] if isinstance(data, dict) else data
        if not isinstance(ws, list):
            raise TaketwoError("word timings must be a list or an object containing words")
        transcript = {"origin": "transcribed export (cache allowed)" if do_transcribe else "supplied timings; not independent speech verification",
                      "file": str(wp), "sha256": fingerprint(wp)}
        (out / "transcript.txt").write_text(pack(ws) + "\n")
        made["transcript"] = str((out / "transcript.txt").resolve())
    if automatic:
        from timeline_view import render as timeline
        for i, item in enumerate(excerpts):
            path = out / 'windows' / f'{i + 1:02d}' / 'timeline.png'
            timeline(str(video_path), item['start'], item['end'], str(path), words, 6)
            item['timeline'] = str(path.resolve())
    if info['has_audio'] and (automatic or audio_evidence):
        from measure import audio_report
        sections = automatic['sections'] if automatic and automatic['sections'] else [{'name': 'whole export', 'start': 0., 'end': picture_duration}]
        stem = {'file': dialogue, 'sha256': fingerprint(Path(dialogue)),
                'provenance': 'Hash-verified compose dialogue; clip/layer ambience and source music may remain, explicit soundtrack excluded'} if dialogue else None
        bed = {'file': soundtrack, 'sha256': fingerprint(Path(soundtrack)),
               'provenance': 'Hash-verified explicit added soundtrack residual, pre-master; includes added music, effects and bed segments'} if soundtrack else None
        audio = audio_report(str(video_path), sections, dialogue=stem, music=bed)
        (out / 'audio-report.json').write_text(json.dumps(audio, indent=2) + '\n')
        if audio['status'] != 'measured':
            raise TaketwoError(f'audio review measurement failed; inspect {out / "audio-report.json"}')
        made['audio_report'] = str((out / 'audio-report.json').resolve())
    if info['has_audio'] and edl and ws:
        made['audio_balance'] = str(level_balance_from_edl(video_path, edl, ws, picture_duration, out, dialogue, soundtrack).resolve())
    measurement = measure(str(video_path), ws, out)
    made["measure"] = measurement["measure"]
    if fingerprint(video_path) != export_hash:
        raise TaketwoError('export changed during evidence gathering; rebuild review from the final file')
    evidence = {"video_sha256": export_hash, "media": info, "artifacts": made,
                "transcript": transcript, "inspection": {"motion": "not recorded", "audio": "not recorded", "visuals": "not recorded"}}
    if automatic and any(fingerprint(Path(p)) != digest for p, digest in automatic['input_hashes'].items()):
        raise TaketwoError('review timing inputs changed during evidence gathering')
    if audio_evidence:
        if fingerprint(Path(audio_evidence)) != evidence_hash:
            raise TaketwoError('audio evidence changed during evidence gathering')
        checked_dialogue(video_path, audio_evidence)
        checked_audio_stem(video_path, audio_evidence, 'soundtrack')
        evidence['audio_evidence'] = {'file': str(Path(audio_evidence).resolve()), 'sha256': fingerprint(Path(audio_evidence))}
    evidence_path.write_text(json.dumps(evidence, indent=2) + "\n")
    lines = [f"# Review evidence: {video_path.name}", "", f"Original video: {video_path}",
             f"SHA256: {evidence['video_sha256']}", "", "Evidence gathered. No creative approval has been recorded.", "",
             "Watch the original export at 1x with sound. Then inspect it muted and open frames at full size.",
             "Use the supplied windows for motion and cut decisions; sheets are navigation, not playback.", "",
             "Record timestamped findings in a separate verdict.md tied to this video hash:",
             "- What was actually watched, heard and read? State unavailable modalities.",
             "- Does the opening earn attention and lead naturally into the promise and proof?",
             "- Do eyelines, spatial relationships, identity, gesture and performance make sense for this scene?",
             "- Are claims supported by the brief, and do spoken words match what is captioned?",
             "- Are text, inserts and the action understandable at mobile size without obscuring each other?",
             "- Are pronunciation, voice continuity, audio seams and the sound mix convincing?",
             "- What specific defects remain, what should change, and what improved since the previous cut?", "",
             f"Transcript provenance: {transcript['origin']}", "",
             *([f"Section levels (video-use rule: effects louder than speech, an end card 15 dB under, music-only louder than dialogue): "
                f"{made['audio_balance']}",
                *[f"- {o['kind']}: {o.get('name') or ''} {o['start']:.2f}-{o['end']:.2f} s, {o['byDb']:+.1f} dB" for o in json.loads(Path(made['audio_balance']).read_text())['observations']], ""]
               if made.get('audio_balance') else []),
             "Frame pages:", *[f"- {p}" for p in pages], ""]
    (out / "review.md").write_text("\n".join(lines))
    return {"evidence": str(evidence_path), "review": str(out / "review.md"), **made}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--out", required=True)
    ap.add_argument("--source"); ap.add_argument("--project")
    ap.add_argument("--words"); ap.add_argument("--transcribe", action="store_true")
    ap.add_argument("--window", action="append", default=[])
    ap.add_argument('--edl'); ap.add_argument('--events'); ap.add_argument('--audio-evidence')
    a = ap.parse_args()
    try:
        result = review(a.video, Path(a.out), a.source, a.project, a.words, a.transcribe, [parse_window(w) for w in a.window], a.edl, a.events, a.audio_evidence)
        print(json.dumps(result, indent=2))
    except (TaketwoError, OSError, ValueError) as exc:
        sys.exit(f"refused: {exc}")


if __name__ == "__main__":
    main()
