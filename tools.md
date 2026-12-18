# Tools, read as needed

Run `scripts/taketwo` by its full path in the Taketwo folder (`${CLAUDE_SKILL_DIR}` in the main
skill), from the user's working folder; `scripts/taketwo new` creates `projects/` there.
`scripts/taketwo run NAME --help` opens the helper's detailed interface. Paths you pass
are relative to the current directory; EDL media paths are relative to the EDL.

| Need | Helper |
|---|---|
| Create a project / inspect local setup | `scripts/taketwo new SLUG`, `scripts/taketwo doctor` |
| Meta reference, Pinterest people/photos, YouTube search/slices, public file | `fetch` |
| Search free recorded SFX, ambience and music | [Openverse audio skill](skills/taketwo-openverse-audio/SKILL.md); public API + `fetch url` |
| Local frames, sheets and light comparison | `image` |
| Exact Kie/Higgsfield image, video, lip-sync or face-swap request | `provider` |
| ElevenLabs TTS, STS, voices, SFX, music, alignment, exact API | `voice` |
| Whisper/Scribe transcript, shifting/merging word timings | `transcribe` |
| Preserve selected dialogue across requests | `script`; [example](examples/script-source.md) |
| Resolve authored word markers and caption forms against heard words | `moments` |
| Source timing, waveforms, loudness, technical measurements | `measure`, `timeline_view`, `cutpoints` |
| Edit layers, captions, graphics, audio, camera motion and chroma | `compose`, `chroma` |
| Reusable hook/edit variants | `variants` |
| Final-file frames, boundary excerpts and audio evidence | `review` |
| Shudder/vibration in moving pictures (phase correlation per segment) | `motion` |

## Pinterest person references

Start with a supplied photo when it fits. Otherwise use the coding agent's configured
[ScrapeCreators MCP](https://docs.scrapecreators.com/integrations/mcp/), then import
the result for downloads and inspection. Pinterest does not need a local
`SCRAPECREATORS_API_KEY`; that key is still used by the separate Meta ad helper.

Record existing search authorization in `budget.json` as `scrapecreators_credits`.
Check that the MCP tool is available before reserving a search. Prepare one page:

```bash
scripts/taketwo run fetch pinterest 'woman car selfie daylight' --project projects/AD --out projects/AD/refs/people --prepare
```

Only when preparation returns `call_mcp: true`, call its `tool`
(`mcp__scrapecreators__v1_pinterest_search`, or the same tool under the client's
ScrapeCreators namespace) once with the exact returned `arguments`. Keep the full
response; do not enable `trim`. Save a JSON envelope under the ignored project:

```json
{
  "request_id": "COPY_FROM_PREPARATION",
  "arguments": {"query": "woman car selfie daylight"},
  "result": {"content": [{"type": "text", "text": "COMPLETE_JSON_TEXT_FROM_MCP"}]}
}
```

`result` is the complete MCP tool return value, not a summary. The importer also
accepts `structuredContent` or the decoded provider JSON body. Copy `request_id`
and `arguments` from preparation, including `cursor` when present. Import it:

```bash
scripts/taketwo run fetch pinterest 'woman car selfie daylight' --project projects/AD --out projects/AD/refs/people --mcp-result projects/AD/refs/people/mcp-result.json -n 12
```

Preparation reserves one ScrapeCreators credit before the agent's call; import
reconciles the returned `credits_charged` once. Without a reported charge the
reservation remains an estimate. These credits are separate from Kie and Higgsfield.
The [Pinterest search response](https://docs.scrapecreators.com/v1/pinterest/search/)
contains pins and a pagination cursor. Neither Python command calls the search API.

The command saves the response in `search.json`, candidates and source links in
`people.json`, plus numbered contact sheets. Images retain their aspect ratio,
are never upscaled and fit 720x1280. Open the sheet and selected full-size files;
results are candidates, not automatically verified real people. Follow the
[production skill](skills/taketwo-production/SKILL.md#find-and-inspect-photographic-references)
for query refinement, individual-image inspection and source checks before choosing
and adapting a photo for an image-edit request.

Once complete, repeat the command without `--prepare` or `--mcp-result` to reuse
the saved page and downloaded images. Existing completed REST receipts still work.
Changing `-n` can select more of that saved page without another API search. To
request another page, use a new output folder and pass `--cursor` from `people.json`'s
`next_cursor` during both preparation and import. A completed preparation returns
`call_mcp: false`; pending/uncertain preparations refuse another call. If a call or
import is interrupted, recover the original tool result and import it into the same
receipt. Inspect failures and provider usage before considering any new paid request;
do not use a new folder just to retry an uncertain call.
No face detector or automatic presenter selection is installed.

## Provider inputs and recovery

Read the current provider schema for the chosen model. Use actual API identifiers,
not a marketing label guessed into an ID. For Kie, save the exact documented
request as `request.json`: `{"model":"EXACT_ID","input":{...}}`. For Higgsfield,
save `{"tool":"generate_video","arguments":{...}}` using its current tool schema.
The same interface supports image and repair models. It does not invent a face
swap or lip-sync API for a model that lacks one.

```bash
scripts/taketwo run provider hf tools
scripts/taketwo run provider hf models 'search phrase' --type video
scripts/taketwo run provider kie submit projects/AD/request.json --speech pilot --project projects/AD --receipt projects/AD/tasks/take.json --estimate 100 --out projects/AD/take.mp4 --dry-run
```

`100` is an example credit estimate, **not a price**. Inspect the resolved request
and pricing before removing `--dry-run`. Explicitly set output size using the
model's documented fields. Video generation stays at or below 720p, meaning the
1280x720 pixel count in any shape: Seedance's 4:3 720p is 1112x834 and is allowed.

Declare `--speech none` for non-speaking footage, `--speech pilot` for a focused
native-speech audition, `--speech reviewed --performance RECORD.json` for
production with accepted listening evidence, or `--speech waived --waiver RECORD.json`
when the user chose to judge speech on the finished video instead of a pilot
(`provider waive-listening --by NAME --quote "their words" --out check/listening-waiver.json`).
Repeat `--performance` for multiple speaker records. The declaration is local and never changes provider input.
Missing/stale/rejected records fail before spend; dry runs check them too. Stills
with image output paths and no bound speech are exempt from the declaration;
unspecified output types need one. Recovery through `status` remains unchanged.
Record actual listening with the [performance-review workflow](skills/taketwo-voice/references/performance-review.md).
An agent must not call a speaking batch non-speaking footage or repeated pilots;
the helper cannot infer intent or establish whether someone really listened.

For image generation, use the smallest supported tier. When the model starts at
1K, set its documented resolution field to `1K` and pass `--out frame.png` (also
supports `.jpg`, `.jpeg`, `.webp`). An image output path permits this native tier;
the request is sent unchanged. On `status`, the temporary download is cleanly
downsampled with Lanczos to fit 720x1280, or 1280x720 for landscape, before becoming
the working file. No cropping, upscaling, added noise or degradation. Transparency
is retained in PNG; prefer PNG to avoid a further lossy image encode. The receipt
records the source dimensions/hash and the working dimensions/hash. Only the
working image is kept locally. Upload that file to the video provider.

The helper still rejects explicit 2K/4K tiers and oversized video requests. A `1K`
tier is not a promise of exact pixel dimensions; inspect the selected provider's
schema. Omitting an output path cannot enable the image exception. Defaults not
expressed in the request cannot be inferred. Input roles and shot fields pass
through unchanged. Bound script objects resolve after local integrity checks.

Submission reserves the estimate and writes a receipt before calling the provider.
Then it returns the job ID. Poll the same receipt:

```bash
scripts/taketwo run provider status projects/AD/tasks/take.json
```

Status checks do not resubmit. Finished downloads are verified; interrupted
downloads use temporary files. If submission timed out without an ID, inspect
provider history and recover that exact job into the receipt. Do not submit it
again merely because the local client failed. Never reuse a receipt for another job.
Kie billing is reconciled when the status response supplies `creditsConsumed`;
otherwise the ledger remains an estimate. Reconcile unpriced refunds or differences
against provider records. Higgsfield estimates are not verified bills.

Upload only selected local assets when required:
`scripts/taketwo run provider upload projects/AD/frame.png`. This uses the configured
upload store and returns a URL; keep receipts and signed URLs inside the ignored
project. Kie uses its [current task API](https://docs.kie.ai/getting-started).

## Voice and sound

For library sounds, start with [Openverse audio](skills/taketwo-openverse-audio/SKILL.md).
Its public search needs no API key; download selected files with the existing
`fetch url` helper. The skill covers auditioning, source licenses and attribution.
Use the generation commands when a suitable recording is unavailable or the brief
calls for an original sound.

```bash
scripts/taketwo run voice api GET /v1/models
scripts/taketwo run voice design 'Native American English ... (identity only)' --text 'In-character preview, 100-1000 chars' --guidance 5 --seed 11 --prefix g5-s11 --project projects/AD --out projects/AD/voice/design
scripts/taketwo run voice measure projects/AD/voice/design/g5-s11-p1.mp3      # pitch median/range, breaks per second
scripts/taketwo run voice create-voice GENERATED_VOICE_ID --name 'AD character' --description 'same description'
scripts/taketwo run voice tts '[smug] It was ELEVEN.' --display 'It was eleven.' --voice VOICE_ID --model eleven_v4 --project projects/AD --out projects/AD/line.mp3
scripts/taketwo run voice sts projects/AD/performance.wav --voice VOICE_ID --project projects/AD --out projects/AD/converted.wav
scripts/taketwo run audio_view view a.wav b.wav --labels 'voice A' 'voice B' --out projects/AD/check/voices.png   # same line, stacked spectrogram + pitch + waveform
scripts/taketwo run audio_view profile a.wav                                   # brightness, body share, tilt, breaks, periodicity
scripts/taketwo run audio_view distinct-voices host=ID goggles=ID cap=ID --out projects/AD/check/voices.wav --project projects/AD   # same sentences per voice + Scribe diarization: merged characters
```

Use [the voice skill](skills/taketwo-voice/SKILL.md) for new speech, audio references
for video, conversion and repair. Upload an accepted audio file with `provider upload`
and attach it through the chosen video model's documented reference fields.
STS aims to preserve the source performance; it is not a dependable way to add
acting to a flat read or rewrite a wrong word. Direct and hear better source audio
first, then recheck the conversion. Check model support and features in [ElevenLabs documentation](https://elevenlabs.io/docs/api-reference/speech-to-speech/convert).
The generic `voice api` exposes newer fields without helper rewrites. A writing
call requires `--estimate` in USD. Convenience voice/transcription commands record
dated cost estimates; run them sequentially and reconcile actual usage. Network
failure is not proof a paid request was unbilled. ASR and forced alignment cannot
certify pronunciation or lip sync.

`transcribe compare` returns `transcript_match` for equal normalized text, or
`listen` with ordered differences. The former replaces the old ambiguous `pass`;
it never certifies pronunciation. Even one changed name or missing word requires
inspection, regardless of whole-script similarity. An ASR mismatch is an inspection
request, not authorization to regenerate a take.

## Editing and review

`compose.py`'s opening docstring is the detailed EDL reference. Its defaults are
editable, not a required visual style. A minimal EDL is:

```json
{
  "size": [720, 1280],
  "canvas": [720, 1280],
  "fps": 30,
  "segments": [{"src": "take.mp4", "in": 0, "out": 6, "audio": "clip"}]
}
```

```bash
scripts/taketwo run compose validate projects/AD/edit.json
scripts/taketwo run compose projects/AD/edit.json --out projects/AD/final.mp4
scripts/taketwo run review projects/AD/final.mp4 --out projects/AD/check --edl projects/AD/edit.json --words projects/AD/final.words.json --audio-evidence projects/AD/compose-result.json   # + audio-balance.json: effects over speech, end card under dialogue, loud music-only
scripts/taketwo run motion projects/AD/final.mp4 --edl projects/AD/edit.json      # "check" = steps above 0.25 px; re-measure with --patch x,y on a fixed object
```

A compose audio mix can stall: twice, ffmpeg 7.0's threaded filter scheduler livelocked on the mix graph (sidechain
ducking plus amix over about 40 inputs) at 100% CPU for 14-19 minutes, and the same job finished on retry. The cause was not
stdin; the second stall happened with stdin closed. compose now runs the mix with one filter thread and a timeout (4x the
video length, at least 120 s), so a stall becomes an error you can rerun (fintech pool ad, 2026-10-15).

Validation (and every render) refuses an audio edit point that lands inside sound:
a voice entry, clip-audio segment or layer cut or started while its source stays
above the speech threshold on both sides, or a split of one source whose fades dip
next to a word. ASR word ends are early, so cut where the waveform is quiet
(`cutpoints` `release`/`onset`/`quiet_point`), not at `end + pad`. A deliberate cut
stays allowed with `"cut_through_sound": "<reason>"` on that item. A transcript match
cannot catch a clipped word: the recognizer still prints it.

The compositor's audio mix stage (one ffmpeg) has stalled at full CPU for 20+ minutes
on renders that a retry finished in seconds (2026-10-14, cause not found). If a render
takes several minutes without progress, kill that ffmpeg and rerun; completed stages
are reused.

For a mixed soundtrack, retain the compositor's result JSON and pass it with
`review --audio-evidence projects/AD/compose-result.json`. It verifies the final
file and aligned stem hashes. Add named phrase intervals with `--events` using
`{"sections":[{"name":"payoff words","start":42.7,"end":43.4}]}` (use the actual
edit times). Inspect the reported masking candidates; absence of a warning is not
proof of intelligibility. Embedded source music may remain in the dialogue stem.

Custom drawing lives beside the EDL in `draw.py` (or EDL `custom_module`). An overlay
`{"kind":"custom","draw":"reveal","at":1,"until":3}` calls
`reveal(frame, t, overlay, draw)`. Inspect existing drawer usage before authoring.
Declare all additional files read by that code in `cache_dependencies`, including
imported modules. `[]` explicitly means none. Without that declaration the picture
is rebuilt; audio remains reusable. Source, code, font and dependency changes alter
cache keys. Completed local stages survive failed final renders. No cache retries
paid generation.

Review the final export at cuts and important motion, with sound where playback
is available. Review helpers create evidence, not a quality verdict. Current
safe-zone measurements are local conventions; use a supplied placement template
when exact platform clearance matters. Keep unverified listening, continuity or
rights questions visible rather than claiming the tools checked them.

For reference analysis, the default `review` sheets sample once per second,
`--source` gives 12 samples, and `--window` gives 4 fps plus a playable excerpt.
These are overview aids, not native-cadence motion evidence. For a fast transition,
extract every decoded frame in its interval and paginate readable sheets with
absolute source timestamps (the existing `timeline_view.frame_clock` reads those
timestamps). Inspect selected frames at full size as well. See the
[creative-grammar guide](skills/taketwo-reference-analysis/references/creative-grammar.md).
