"""Voices: ElevenLabs text to speech with word timings, re-voicing a clip, sound effects, music, measurement.

    scripts/taketwo run voice voices [--search warm] [--shared]         # account voices; --shared searches the public library
    scripts/taketwo run voice add <public_owner_id> <voice_id>          # a shared voice must be added before it can be used
    scripts/taketwo run voice tts "<text>" --voice <id> --out line.mp3 --model <current-model-id>
                                 [--stability 0.5 --similarity 0.75 --style 0 --speed 1.0]   # v3/v4 send only stability + similarity
                                 [--display "untagged script"]   # tags never reach the word timings; display restores spelling
    scripts/taketwo run voice sts <clip.mp4|wav> --voice <id> --out voiced.wav [--no-align]   # keep the clip's timing, swap the voice
    scripts/taketwo run voice sfx "<what it sounds like>" --seconds 1.0 --out whoosh.mp3
    scripts/taketwo run voice music "<style, mood, tempo>" --seconds 30 --out bgm.mp3
    scripts/taketwo run voice measure <audio> [--words words.json]     # seconds, words, wpm, syllables/s, pitch median/p10/p90, range, breaks/s
    scripts/taketwo run voice design "<voice description>" --out dir/ --text "<in-character preview, 100-1000 chars>"
                                 [--guidance 5] [--seed 11] [--prefix g5-s11] [--model eleven_ttv_v3]   # three previews; measure; then create-voice
    scripts/taketwo run voice create-voice <generated_voice_id> --name "..." --description "..."
    scripts/taketwo run voice isolate <audio> --out clean.mp3                        # remove background noise
    scripts/taketwo run voice align <audio> "<script or file>" --out words.json        # forced alignment: the script's exact words on the audio's timings
    scripts/taketwo run voice api <GET|POST> </v1/path> [--json '{}'] [--form k=v ...] [--file field=path ...] [--out file]   # any ElevenLabs endpoint
    Common tts/sts/sfx/music settings are available as flags (--seed, --language, --previous-text, --next-text, --normalize,
    --format, --influence, --loop, --denoise ...); what has no flag goes through `api`. https://elevenlabs.io/docs/api-reference

tts writes audio and character-alignment word timings. Confirm the current model
and supported settings with GET /v1/models and official documentation. STS aims to
preserve performance; optional envelope alignment only corrects a global lag.
Voice conversion does not reliably add acting to a flat source read; direct and
listen to a better source performance first, then recheck the converted output.
Listen and inspect lip sync; a matching transcript cannot prove pronunciation.
Paid calls record estimates, not verified invoices. Run paid convenience calls
sequentially against a project budget; use api --estimate for exact newer fields.
"""
from __future__ import annotations

import argparse
import re
import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import TaketwoError, budget_gate, env, project_dir, spend, duration_of, ledger_lock  # noqa: E402

EL = "https://api.elevenlabs.io/v1"


def hdr(json_: bool = True) -> dict:
    h = {"xi-api-key": env("ELEVENLABS_API_KEY")}
    if json_:
        h["Content-Type"] = "application/json"
    return h


def voices(search: str | None, shared: bool) -> list[dict]:
    if shared:
        r = requests.get(f"{EL}/shared-voices", headers=hdr(False), params={"search": search or "", "page_size": 30}, timeout=60); r.raise_for_status()
        return [{"id": v["voice_id"], "name": v["name"], "owner": v.get("public_owner_id"), "gender": v.get("gender"), "age": v.get("age"), "accent": v.get("accent"), "use": v.get("use_case"), "desc": (v.get("description") or "")[:80], "preview": v.get("preview_url")} for v in r.json().get("voices", [])]
    out = []; token = None
    for _ in range(20):
        r = requests.get(f"{EL.replace('/v1', '/v2')}/voices", headers=hdr(False), params={"page_size": 100, **({"next_page_token": token} if token else {})}, timeout=60); r.raise_for_status(); j = r.json()
        out += [{"id": v["voice_id"], "name": v["name"], "category": v.get("category"), "gender": (v.get("labels") or {}).get("gender"), "accent": (v.get("labels") or {}).get("accent"), "age": (v.get("labels") or {}).get("age"), "desc": (v.get("labels") or {}).get("description"), "preview": v.get("preview_url")} for v in j.get("voices", [])]
        if not j.get("has_more") or not j.get("next_page_token"):
            break
        token = j["next_page_token"]
    if search:
        s = search.lower(); out = [v for v in out if s in json.dumps(v).lower()]
    return out


def add_voice(owner: str, voice_id: str) -> dict:
    r = requests.post(f"{EL}/voices/add/{owner}/{voice_id}", headers=hdr(), json={"new_name": voice_id}, timeout=60)
    return {"status": r.status_code, "body": r.text[:200]}


def words_from_alignment(al: dict) -> list[dict]:
    chars, starts, ends = al.get("characters", []), al.get("character_start_times_seconds", []), al.get("character_end_times_seconds", [])
    words = []; cur = ""; s = None
    for c, a, b in zip(chars, starts, ends):
        if c.isspace():
            if cur:
                words.append({"text": cur, "start": round(s, 3), "end": round(prev_end, 3)}); cur = ""
            continue
        if not cur:
            s = a
        cur += c; prev_end = b
    if cur:
        words.append({"text": cur, "start": round(s, 3), "end": round(prev_end, 3)})
    return words


def spoken_words(words: list[dict]) -> list[dict]:
    """Alignment words minus delivery tags. v3/v4 align the tags you send ("[smug]", "[catching his breath]") as if
    they were words; they are not speech and must not reach captions or edit anchors."""
    out, in_tag = [], False
    for w in words:
        t = w["text"]
        if t.startswith("["):
            in_tag = True
        if not in_tag:
            out.append(w)
        if t.endswith("]") or "]" in t:
            in_tag = False
    return out


def display_words(words: list[dict], display: str) -> list[dict]:
    """Put the display script's spelling on spoken words ("ELEVEN." stress capitals -> "eleven."; "Bright Ledger" stays as
    timed). Only when the word counts match and each pair is the same word; otherwise the timed text is kept."""
    shown = display.split()
    key = lambda s: re.sub(r"\W", "", s).lower()
    if len(shown) != len(words) or any(key(a["text"]) != key(b) for a, b in zip(words, shown)):
        return words
    return [{**w, "text": s} for w, s in zip(words, shown)]


def tts_settings(model: str, stability: float, similarity: float, style: float, speed: float, speaker_boost: bool) -> dict:
    """Eleven v3/v4 document only Stability and Similarity (no Style or Speed; checked 2026-10-15). Older models keep the full set."""
    if model.startswith(("eleven_v3", "eleven_v4")):
        return {"stability": stability, "similarity_boost": similarity}
    return {"stability": stability, "similarity_boost": similarity, "style": style, "use_speaker_boost": speaker_boost, "speed": speed}


def tts(text: str, voice: str, out: Path, model: str, stability: float, similarity: float, style: float, speed: float, project: Path | None, seed: int | None = None, language: str | None = None, previous_text: str | None = None, next_text: str | None = None, normalize: str | None = None, fmt: str = "mp3_44100_128", speaker_boost: bool = True, display: str | None = None) -> dict:
    budget_gate(project or project_dir(), round(len(text) / 1000 * 0.30, 4), unit="usd")
    body = {"text": text, "model_id": model, "voice_settings": tts_settings(model, stability, similarity, style, speed, speaker_boost)}
    for k, v in (("seed", seed), ("language_code", language), ("previous_text", previous_text), ("next_text", next_text), ("apply_text_normalization", normalize)):
        if v is not None:
            body[k] = v
    r = requests.post(f"{EL}/text-to-speech/{voice}/with-timestamps", headers=hdr(), params={"output_format": fmt}, json=body, timeout=300)
    if r.status_code >= 300:
        raise RuntimeError(f"tts {r.status_code}: {r.text[:300]}")
    j = r.json(); out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(base64.b64decode(j["audio_base64"]))
    words = spoken_words(words_from_alignment(j.get("alignment") or j.get("normalized_alignment") or {}))
    if display:
        words = display_words(words, display)
    Path(str(out) + ".words.json").write_text(json.dumps({"engine": "elevenlabs-alignment", "text": display or text, "input": text,
                                                         "model": model, "voice": voice, "voice_settings": body["voice_settings"], "words": words}, indent=1))
    spend(project or project_dir(), "elevenlabs", "tts", round(len(text) / 1000 * 0.30, 4), "usd", f"estimate; {out.name} {len(text)} chars")
    return {"file": str(out), "words": str(out) + ".words.json", "seconds": round(duration_of(out), 2), "n_words": len(words), "last_word_end": words[-1]["end"] if words else None}


def envelope(path: str, sr: int = 8000) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    hop = sr // 100; n = len(x) // hop
    e = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1)); return e - e.mean()


def lag_seconds(a: str, b: str, max_lag_s: float = 1.5) -> float:
    """Seconds the second file lags the first (positive = second starts later)."""
    ea, eb = envelope(a), envelope(b); n = min(len(ea), len(eb)); ea, eb = ea[:n], eb[:n]
    best, best_lag = -1e9, 0
    m = min(int(max_lag_s * 100), max(0, n - 2))   # a clip shorter than the search range ("Eleven?!", 1.2 s) crashed the dot product
    for lag in range(-m, m + 1):
        c = np.dot(ea[: n - lag], eb[lag:]) if lag >= 0 else np.dot(ea[-lag:], eb[: n + lag])
        if c > best:
            best, best_lag = c, lag
    return best_lag / 100.0


def sts(src: str, voice: str, out: Path, align: bool, project: Path | None, model: str = "eleven_multilingual_sts_v2", seed: int | None = None, denoise: bool = False) -> dict:
    proj = project or project_dir()
    estimate = round(duration_of(src) / 60 * 0.30, 4)
    budget_gate(proj, estimate, unit="usd")
    data = {"model_id": model, "remove_background_noise": str(denoise).lower()}
    if seed is not None:
        data["seed"] = str(seed)
    with tempfile.TemporaryDirectory() as td:
        wav = f"{td}/in.wav"; subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-ar", "44100", wav], check=True)
        with open(wav, "rb") as f:
            r = requests.post(f"{EL}/speech-to-speech/{voice}", headers=hdr(False), params={"output_format": "mp3_44100_128"}, data=data, files={"audio": ("in.wav", f, "audio/wav")}, timeout=600)
        if r.status_code >= 300:
            raise RuntimeError(f"sts {r.status_code}: {r.text[:300]}")
        out.parent.mkdir(parents=True, exist_ok=True)
        raw = str(out.with_suffix('.provider.mp3')); Path(raw).write_bytes(r.content)
        spend(proj, "elevenlabs", "sts", estimate, "usd", f"estimate; {out.name}; provider audio saved before alignment")
        lag = lag_seconds(wav, raw) if align else 0.0
        out.parent.mkdir(parents=True, exist_ok=True)
        pre = ["-ss", f"{lag:.3f}"] if lag > 0.02 else []
        post = ["-af", f"adelay={int(-lag * 1000)}|{int(-lag * 1000)}"] if lag < -0.02 else []
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *pre, "-i", raw, *post, "-ac", "1", "-ar", "44100", str(out)], check=True)
    return {"file": str(out), "raw": raw, "lag_corrected_s": round(lag, 3)}


def sfx(prompt: str, seconds: float | None, out: Path, project: Path | None, influence: float = 0.6, loop: bool = False, fmt: str | None = None) -> Path:
    body = {"text": prompt, "prompt_influence": influence, "loop": loop}
    if seconds:
        body["duration_seconds"] = seconds  # 0.5 to 30; unset lets the model pick a length for the prompt
    r = requests.post(f"{EL}/sound-generation", headers=hdr(), params={"output_format": fmt} if fmt else None, json=body, timeout=300)
    if r.status_code >= 300:
        raise RuntimeError(f"sfx {r.status_code}: {r.text[:300]}")
    out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(r.content)
    spend(project or project_dir(), "elevenlabs", "sfx", 0.02, "usd", f"estimate; {out.name}"); return out


def music(prompt: str, seconds: float, out: Path, project: Path | None, seed: int | None = None, fmt: str | None = None) -> Path:
    """ElevenLabs music from a prompt. The docs allow seed only with a composition plan, so a seed here is sent and the API answers;
    a plan (sections, styles, seed) goes through `api POST /v1/music`."""
    body = {"prompt": prompt, "music_length_ms": int(seconds * 1000)}
    if seed is not None:
        body["seed"] = seed
    r = requests.post(f"{EL}/music", headers=hdr(), params={"output_format": fmt} if fmt else None, json=body, timeout=600)
    if r.status_code >= 300:
        raise RuntimeError(f"music {r.status_code}: {r.text[:300]}")
    out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(r.content)
    spend(project or project_dir(), "elevenlabs", "music", round(seconds / 60 * 0.50, 3), "usd", f"estimate; {out.name}"); return out


def design(description: str, out_dir: Path, text: str | None, model: str, project: Path | None, guidance: float | None = None,
           seed: int | None = None, loudness: float | None = None, enhance: bool = False, prefix: str = "preview") -> list[dict]:
    """Voice design: three previews for a described voice; pick one by ear, then create-voice with its generated_voice_id.
    Charged by the preview text's characters (one charge for all three). The preview text is a performance script: write it
    in character, 100-1000 chars. Guidance: lower is freer and more natural, higher follows the description more closely.
    Writes <prefix>-p<n>.mp3 and <prefix>.request.json (exact request + generated ids), so rounds do not overwrite each other."""
    estimate = round(len(text) / 1000 * 0.30, 4) if text else 0.05
    budget_gate(project or project_dir(), estimate, unit="usd")
    body = {"voice_description": description, "model_id": model}
    if text:
        body["text"] = text
    else:
        body["auto_generate_text"] = True
    for k, v in (("guidance_scale", guidance), ("seed", seed), ("loudness", loudness)):
        if v is not None:
            body[k] = v
    if enhance:
        body["should_enhance"] = True
    r = requests.post(f"{EL}/text-to-voice/design", headers=hdr(), json=body, timeout=300)
    if r.status_code >= 300:
        raise RuntimeError(f"voice design {r.status_code}: {r.text[:300]}")
    out_dir.mkdir(parents=True, exist_ok=True); previews = []
    for i, pv in enumerate(r.json().get("previews") or []):
        f = out_dir / f"{prefix}-p{i + 1}.mp3"; f.write_bytes(base64.b64decode(pv["audio_base_64"])); previews.append({"file": str(f), "generated_voice_id": pv.get("generated_voice_id"), "seconds": pv.get("duration_secs")})
    (out_dir / f"{prefix}.request.json").write_text(json.dumps({"request": body, "previews": previews}, indent=1))
    spend(project or project_dir(), "elevenlabs", "voice-design", estimate, "usd", f"estimate; {prefix}; {description[:40]}"); return previews


def create_voice(generated_voice_id: str, name: str, description: str) -> dict:
    r = requests.post(f"{EL}/text-to-voice", headers=hdr(), json={"voice_name": name, "voice_description": description, "generated_voice_id": generated_voice_id}, timeout=120)
    if r.status_code >= 300:
        raise RuntimeError(f"create voice {r.status_code}: {r.text[:300]}")
    return r.json()


def isolate(src: str, out: Path, project: Path | None) -> Path:
    """Audio isolation: strip background noise from a recording (a room tone, a fan, traffic)."""
    budget_gate(project or project_dir(), round(duration_of(src) / 60 * 0.10, 4), unit="usd")
    with open(src, "rb") as f:
        r = requests.post(f"{EL}/audio-isolation", headers=hdr(False), files={"audio": (Path(src).name, f)}, timeout=600)
    if r.status_code >= 300:
        raise RuntimeError(f"audio isolation {r.status_code}: {r.text[:300]}")
    out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(r.content)
    spend(project or project_dir(), "elevenlabs", "isolation", round(duration_of(src) / 60 * 0.10, 4), "usd", f"estimate; {out.name}"); return out


def align(audio: str, script: str, out: Path, project: Path | None) -> Path:
    """Place expected words on audio timings. This can force unheard words into place;
    compare against independent ASR and listening before treating it as caption evidence."""
    text = Path(script).read_text() if Path(script).exists() else script
    budget_gate(project or project_dir(), round(duration_of(audio) / 3600 * 0.40, 4), unit="usd")
    with open(audio, "rb") as f:
        r = requests.post(f"{EL}/forced-alignment", headers=hdr(False), files={"file": (Path(audio).name, f)}, data={"text": text}, timeout=600)
    if r.status_code >= 300:
        raise RuntimeError(f"forced alignment {r.status_code}: {r.text[:300]}")
    j = r.json(); words = [{"text": w.get("text"), "start": round(float(w.get("start", 0)), 3), "end": round(float(w.get("end", 0)), 3), "loss": w.get("loss")} for w in (j.get("words") or [])]
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps({"engine": "elevenlabs-forced-alignment", "words": words}, indent=1))
    spend(project or project_dir(), "elevenlabs", "alignment", round(duration_of(audio) / 3600 * 0.40, 4), "usd", f"estimate; {out.name}"); return out


def api(method: str, path: str, body: dict | None, form: dict | None, files: dict | None, out: Path | None, project: Path | None = None, estimate: float | None = None) -> dict | Path:
    """Exact ElevenLabs endpoint. Writes require an explicit USD estimate, reserved
    before submission. A network error leaves that estimate pending; do not blindly retry."""
    path = path if path.startswith("/") else "/" + path
    url = (EL[: -len("/v1")] + path) if re.match(r"^/v\d+(/|$)", path) else EL + path  # /v1/... and /v2/... as the docs write them; bare paths get /v1
    if method.upper() != "GET":
        if estimate is None:
            raise TaketwoError("a writing API call requires --estimate in USD (0 only for a confirmed free endpoint)")
        with ledger_lock(project or project_dir()):
            budget_gate(project or project_dir(), estimate, unit="usd", provider="elevenlabs")
            spend(project or project_dir(), "elevenlabs", f"api {method.upper()} {path}", estimate, "usd", "reserved estimate; reconcile against provider usage")
    opened = {k: (Path(v).name, open(v, "rb")) for k, v in (files or {}).items()}
    try:
        if opened or form:
            r = requests.request(method, url, headers=hdr(False), data=form or {}, files=opened or None, timeout=900)
        else:
            r = requests.request(method, url, headers=hdr(), json=body, timeout=900)
    finally:
        for _, f in opened.values():
            f.close()
    if r.status_code >= 300:
        raise RuntimeError(f"elevenlabs {path} {r.status_code}: {r.text[:300]}")
    ctype = r.headers.get("content-type", "")
    if out:   # JSON too: the printed form is cut at 4,000 characters, so long listings (shared voices) need the file
        out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(r.content); return out
    try:
        return r.json()
    except Exception:
        return {"text": r.text[:2000]}


def pitch_stats(f0: np.ndarray, hop: float = 0.02) -> dict:
    """Register and movement of a pitch track (NaN = unvoiced): median, p10/p90, p10-p90 range in semitones, and pitch
    breaks per voiced second (adjacent voiced frames more than 4 semitones apart: cracks, flips, laughs; tracker octave
    errors count too). Proxies for comparing designed voices, not a judgement of how they sound."""
    v = ~np.isnan(f0); fv = f0[v]
    if fv.size < 10:
        return {"pitch_median_hz": round(float(np.median(fv)), 1) if fv.size else None}
    st = 12 * np.log2(np.where(v, f0, 1.0) / 100.0)
    breaks = int(np.sum(v[1:] & v[:-1] & (np.abs(np.diff(st)) > 4)))
    p10, p90 = np.percentile(fv, 10), np.percentile(fv, 90)
    return {"pitch_median_hz": round(float(np.median(fv)), 1), "pitch_p10_hz": round(float(p10), 1), "pitch_p90_hz": round(float(p90), 1),
            "pitch_range_st": round(float(12 * np.log2(p90 / p10)), 1), "pitch_breaks_per_s": round(breaks / (v.sum() * hop), 2)}


def measure(audio: str, words_path: str | None) -> dict:
    from measure import pitch_track, wav_samples, count_syllables
    x = wav_samples(audio); ts, f0, per = pitch_track(x)
    out = {"seconds": round(duration_of(audio), 2), **pitch_stats(f0)}
    if words_path:
        j = json.load(open(words_path)); ws = j["words"] if isinstance(j, dict) else j
        if ws:
            text = " ".join(w["text"] for w in ws); span = ws[-1]["end"] - ws[0]["start"]
            out.update({"words": len(ws), "wpm": round(len(ws) / span * 60) if span else None, "syllables_per_s": round(count_syllables(text) / span, 2) if span else None, "first_word": ws[0]["start"], "last_word_end": ws[-1]["end"]})
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("voices"); v.add_argument("--search"); v.add_argument("--shared", action="store_true")
    ad = sub.add_parser("add"); ad.add_argument("owner"); ad.add_argument("voice_id")
    t = sub.add_parser("tts"); t.add_argument("text"); t.add_argument("--voice", required=True); t.add_argument("--out", required=True); t.add_argument("--model", required=True); t.add_argument("--seed", type=int); t.add_argument("--language"); t.add_argument("--previous-text"); t.add_argument("--next-text"); t.add_argument("--normalize", choices=["auto", "on", "off"]); t.add_argument("--format", default="mp3_44100_128"); t.add_argument("--no-speaker-boost", action="store_true")
    t.add_argument("--stability", type=float, default=0.5); t.add_argument("--similarity", type=float, default=0.75); t.add_argument("--style", type=float, default=0.0); t.add_argument("--speed", type=float, default=1.0); t.add_argument("--project")
    t.add_argument("--display", help="untagged display script: word timings take its spelling (tags are always dropped)")
    s = sub.add_parser("sts"); s.add_argument("src"); s.add_argument("--voice", required=True); s.add_argument("--out", required=True); s.add_argument("--no-align", action="store_true"); s.add_argument("--project"); s.add_argument("--model", default="eleven_multilingual_sts_v2"); s.add_argument("--seed", type=int); s.add_argument("--denoise", action="store_true", help="remove background noise from the input first")
    f = sub.add_parser("sfx"); f.add_argument("prompt"); f.add_argument("--seconds", type=float, default=None, help="0.5 to 30; unset lets the model choose"); f.add_argument("--out", required=True); f.add_argument("--project"); f.add_argument("--influence", type=float, default=0.6); f.add_argument("--loop", action="store_true"); f.add_argument("--format")
    m = sub.add_parser("music"); m.add_argument("prompt"); m.add_argument("--seconds", type=float, default=30); m.add_argument("--out", required=True); m.add_argument("--project"); m.add_argument("--seed", type=int); m.add_argument("--format")
    me = sub.add_parser("measure"); me.add_argument("audio"); me.add_argument("--words")
    de = sub.add_parser("design"); de.add_argument("description"); de.add_argument("--out", required=True); de.add_argument("--text"); de.add_argument("--model", default="eleven_ttv_v3"); de.add_argument("--project")
    de.add_argument("--guidance", type=float, help="0-100; lower = freer/more natural, higher = closer to the description"); de.add_argument("--seed", type=int)
    de.add_argument("--loudness", type=float); de.add_argument("--enhance", action="store_true"); de.add_argument("--prefix", default="preview", help="file prefix per round, e.g. g5-s11")
    cv = sub.add_parser("create-voice"); cv.add_argument("generated_voice_id"); cv.add_argument("--name", required=True); cv.add_argument("--description", required=True)
    iso = sub.add_parser("isolate"); iso.add_argument("src"); iso.add_argument("--out", required=True); iso.add_argument("--project")
    al = sub.add_parser("align"); al.add_argument("audio"); al.add_argument("script"); al.add_argument("--out", required=True); al.add_argument("--project")
    ap_ = sub.add_parser("api"); ap_.add_argument("method", choices=["GET", "POST", "DELETE", "PATCH"]); ap_.add_argument("path", help="/v1/... as the docs write it"); ap_.add_argument("--json"); ap_.add_argument("--form", action="append", default=[], help="k=v (repeatable)"); ap_.add_argument("--file", action="append", default=[], help="field=path (repeatable)"); ap_.add_argument("--out"); ap_.add_argument("--project"); ap_.add_argument("--estimate", type=float, help="USD estimate required for writing calls")
    a = ap.parse_args()
    proj = project_dir(a.project) if getattr(a, "project", None) else None
    try:
        _dispatch(a, proj)
    except TaketwoError as e:
        sys.exit(f"refused: {e}")


def _dispatch(a, proj) -> None:
    if a.cmd == "design":
        print(json.dumps(design(a.description, Path(a.out), a.text, a.model, proj, guidance=a.guidance, seed=a.seed, loudness=a.loudness,
                                enhance=a.enhance, prefix=a.prefix), indent=1)); return
    if a.cmd == "create-voice":
        print(json.dumps(create_voice(a.generated_voice_id, a.name, a.description), indent=1)); return
    if a.cmd == "isolate":
        print(isolate(a.src, Path(a.out), proj)); return
    if a.cmd == "align":
        print(align(a.audio, a.script, Path(a.out), proj)); return
    if a.cmd == "api":
        for x in a.form + a.file:
            if "=" not in x:
                raise TaketwoError(f"--form and --file take key=value, got {x!r}")
        r = api(a.method, a.path, json.loads(a.json) if a.json else None, dict(x.split("=", 1) for x in a.form) or None, dict(x.split("=", 1) for x in a.file) or None, Path(a.out) if a.out else None, proj, a.estimate)
        print(r if isinstance(r, Path) else json.dumps(r, indent=1)[:4000]); return
    if a.cmd == "voices":
        for x in voices(a.search, a.shared):
            print(json.dumps(x))
    elif a.cmd == "add":
        print(add_voice(a.owner, a.voice_id))
    elif a.cmd == "tts":
        print(json.dumps(tts(a.text, a.voice, Path(a.out), a.model, a.stability, a.similarity, a.style, a.speed, proj, seed=a.seed, language=a.language, previous_text=a.previous_text, next_text=a.next_text, normalize=a.normalize, fmt=a.format, speaker_boost=not a.no_speaker_boost, display=a.display), indent=1))
    elif a.cmd == "sts":
        print(json.dumps(sts(a.src, a.voice, Path(a.out), not a.no_align, proj, model=a.model, seed=a.seed, denoise=a.denoise)))
    elif a.cmd == "sfx":
        print(sfx(a.prompt, a.seconds, Path(a.out), proj, influence=a.influence, loop=a.loop, fmt=a.format))
    elif a.cmd == "music":
        print(music(a.prompt, a.seconds, Path(a.out), proj, seed=a.seed, fmt=a.format))
    else:
        print(json.dumps(measure(a.audio, a.words), indent=1))


if __name__ == "__main__":
    main()
