# Believable character voices

Use for realistic presenters, interviews, dialogue and narration, especially when
correctly pronounced speech still feels synthetic. This is a casting and listening
workflow, not a promise of indistinguishable audio. The example prompts below are
original starting points, not auditioned presets.

## Cast the character

Inspect the approved portrait or footage and the intended role. When a performance
reference is supplied, hear representative moments and note the changes: opening
attack, stressed words, pace, pitch movement, pauses and phrase endings. Preserve
useful timecodes. A transcript alone cannot describe this performance.

Write a compact casting brief in the existing project notes: intended vocal age
and register, language/dialect from the brief, texture, relationship to the listener,
emotional range, setting, current activity, physical state and recording situation.
These are creative choices, not deductions about a real person's identity or
temperament from their face. Describe the desired
sound directly. Sarah's authoritative presenter voice need not fit a hesitant street
interviewee, and authority does not require shouting or an artificially low pitch.

**NEVER USE STOCK ELEVENLABS VOICES (PREMADE OR VOICE LIBRARY). EVERY CHARACTER GETS AN
ORIGINAL VOICE DESIGN unless the user explicitly authorizes a permitted clone.**
(User rule, 2026-10-15: library voices came out too deep and too
polished; "our people are not voice actors".)

Choose the source that fits:

- **Voice Design (default for a new character):** read the
  [Voice Design prompt references](voice-design/INDEX.md) and their [strategy](voice-design/strategy.md)
  first. In short: put the engineering block first (language and variant with negations, gender,
  age, quality, pitch and timbre, how the sounds are made) and persona last; name the polished
  sound you don't want; leave out FX words such as "phone". Write a 200–600 character in-character
  preview text with restarts, fillers and small reactions, because it shapes the performance and
  pace. Audition two guidance values and give the user the previews.
- **Stock / Voice Library voices:** not allowed. Do not shortlist, audition or add them.
- **Authorized clone:** only when the user explicitly requests their own voice,
  a voice they have permission to use, or their own synthetic character. Record
  the authorization and source in the project. The same direction and pre-batch
  listening checks apply; identity matching cannot approve the delivery.
- **Voice Remixing:** refine one of our own designed voices' texture or register when
  supported. Never remix a stock or library voice (that is a stock voice under the rule
  above). Compare with the original so a useful voice is not lost to unnecessary
  transformation.
- **Speech-to-speech:** use a permitted performance of the exact selected script
  when control of acting is the main problem. A guide recording is optional; a
  flat TTS input is not automatically improved by converting it to another voice.
  Conversion does not rewrite unrelated reference dialogue into the new script.

Use an accepted designed or explicitly authorized cloned target for speech-to-speech,
never a stock voice. Public YouTube and X examples are performance references to
study; public availability alone is not authorization to clone their speaker.

## Let the scene shape the performance

Choose a voice capable of the scene's range, then direct the moment. Note what the
person is doing or has just done, how they feel, whom they address and how close
the microphone is. Keep identity separate from temporary state: the same character
can sound composed at a cafe and winded after exercise without changing voices.

| Scene evidence | Direction to audition |
|---|---|
| Seated with a friend in a quiet cafe | Relaxed conversational volume, easy phrase endings and attentive pauses. A worried conversation can still be tense; the cafe does not prescribe calmness. |
| Just finished a hard gym set | Mild exertion, breath recovery between complete thoughts and gradually settling pace. A trainer resting between demonstrations may speak normally. |
| Just surfaced after swimming laps | A brief recovery breath and effort in the first phrase, easing as they recover. Being wet or standing beside a pool alone does not establish breathlessness. |

Translate only the relevant direction into supported controls or tags. Preserve
intelligibility and whole words; avoid continuous panting or adding breaths to
every sentence. Carry the same state into body movement and visible breathing in
the video prompt. When matching a supplied performance, use its observed state
over a generic expectation about the location.

Treat room acoustics separately from acting. Keep the speech source clean, then
match microphone perspective, ambience and reverberation in the mix where needed.
A tiled pool may sound different from a close studio microphone, but reverb and
background noise must not hide the dialogue.

## Design identity, then direct the passage

Example casting prompt for a confident presenter:

> Native American English. Adult female voice, warm lower-middle register, clear
> resonance and a faint husky texture. An experienced news presenter addressing one
> viewer. Conversational confidence, varied intonation, crisp but unforced diction
> and firm sentence endings. Clean broadcast recording.

Example for a casual interview guest:

> Native American English. Adult male voice in a comfortable middle register, light
> vocal grain and relaxed articulation. An approachable person answering a question
> in conversation. Responsive changes in pitch and pace, clear complete phrases,
> and natural uncertainty when considering an answer. Clean speech recording.

Adapt these attributes to the current character. Do not copy the same husky,
commanding persona onto every face. Keep voice design free of contradictory
instructions such as simultaneously whispering and booming.

Direct an actual passage by intention. For the illustrative line "That number looks
reassuring. But look at what it leaves out. This is the part that changes the
picture", a direction could be: begin assured; turn skeptical at "leaves out";
briefly let that land; deliver the final consequence clearly and firmly. For an
interview answer, a question may cause a small thinking pause followed by a quicker,
more certain explanation. These are choices for those passages, not a universal
rhythm. Preserve the selected script; do not add fillers or invented claims to
make it sound spontaneous.

Translate only salient changes into supported delivery tags, punctuation or
controls. Use capitals sparingly for an important word. Excessive tags, breaths,
laughter, vocal fry or emphasis can become another synthetic mannerism. A convincing
hook can start decisively without every subsequent sentence getting louder. Generate
connected phrases with enough context for the thought to develop; isolated words
stitched together usually cannot preserve that performance.

For v4/v3, delivery tags such as `[curious]`, `[excited]` or `[whispers]` describe
how speech is performed; reactions such as `[exhales]` or `[laughs]` can add audible
events. Use reactions only where the character would actually make them. Do not
transfer this syntax to another model without checking support.

An original tagged version to audition, not a verified preset:

```text
[measured] That number looks reassuring.
[curious] But look at what it leaves OUT.
[measured] This is the part that changes the picture.
```

Compare this with the same voice reading the untagged passage. Retain only cues
that improve the intended performance. A tag does not guarantee a precise emotion
or duration. Punctuation can suggest a pause; measure the resulting audio rather
than treating an ellipsis as a timed hold. Keep the canonical script without tags
and match captions to the actual spoken words, excluding non-speech reactions.

## Audition before expanding

Use the real hook plus a connected explanation, usually a short passage around
10–20 seconds. Include a separate risky-name or CTA excerpt if needed. For an
uncertain casting choice, two to four plausible voices are a useful starting
comparison, not a mandatory quota. Within the existing budget, separate tests:
compare voices with the same text/model/direction, then refine the best candidate's
delivery. If a voice needs a different supported model, label that comparison as
a voice-and-model combination; do not attribute the result to one variable.

Keep the original audio. Match playback loudness for comparison, avoiding a false
preference for the loudest take. Listen without music first, then alongside the
approved portrait and a short moving performance. Check:

| Question | Evidence to record |
|---|---|
| Does the first phrase make the intended impression? | Exact opening word, attack and emphasis; note a weak lead-in or clipped consonant. |
| Does she sound as though she understands the sentence? | Meaningful stress and connected phrasing; note sing-song cadence, identical endings or mechanical pauses. |
| Does the voice belong to this character and scene? | Fit with the intended persona, current activity, exertion, expressions and microphone distance; note breath or delivery that contradicts the body. |
| Does the voice stay credible beyond the hook? | Pronunciation, accent/register consistency, metallic vowels, buzzing, sudden timbre shifts or exaggerated breath sounds. |
| Does it survive the finished mix? | Intelligible words, preserved expression, clean joins and synchronized articulation at delivery speed. |

Cite the problem's time and phrase, choose a targeted change, and compare again.
When direction changes do not repair a poor casting choice, change the voice or
route instead of buying many near-identical takes. Stop when the brief is met and
known defects are resolved; a self-assigned score of ten is not evidence. Use
available audio perception or recorded human feedback. ASR, waveform plots and
opening a player do not establish that anyone heard the performance. Mark unheard
judgments as unverified and supply the audition files for listening.

Before listening, locate possible problems with the measurement aids in
[audio_view.py](../../../helpers/audio_view.py) (after video-use's "read it, don't watch it"):
- `view` stacks the candidates' spectrogram, pitch line and waveform for the **same line**. Read it as follows: heavy bands
  below ~150 Hz sound chest-y or deep; energy in 1–4 kHz sounds bright; a jagged pitch line means cracks; a continuous low
  band is rumble. A broadband burst over an added breath means the breath is masked.
- `profile` gives brightness, body share, tilt, breaks and periodicity. On the pool-ad Goggles lines these ranked the
  voices the way the user did ("too deep and perfect" was the darkest and smoothest). Compare only identical words.
- `distinct-voices host=ID goggles=ID cap=ID` has every voice read the same sentences through one model, then runs Scribe
  diarization. A merge means two characters may sound like the same person. Never diarize a mix of routes (clean TTS lines
  plus speech converted from location takes): it splits by condition, and on the pool-ad reel it falsely merged Cap with
  Goggles even after Cap's lines were converted into the host's voice. Scribe tags reactions such as `(laughs)` only
  sometimes; no tag is not proof that a breath is inaudible, so look at it in `view`.
These narrow the choice and catch defects; the user's ear still decides.

Preserve natural phrase breaks when editing. Diagnose over-denoising, aggressive
compression, time stretching or loud music separately from synthesis. Compare dry
audio with the processed track before regenerating a good take. Match the acoustic
perspective to the scene without degrading clarity or adding noise as a realism hack.

## Use the actual model's controls

Provider guidance checked 2026-10-15; verify current support before a paid request:

- [Voice Design](https://elevenlabs.io/docs/eleven-creative/voices/voice-design)
  separates the description from preview text. Higher guidance is not automatically
  better; strict adherence can hurt naturalness. Use a passage suited to the role.
- [Eleven v4](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/eleven-v4)
  documents Stability and Similarity, not Style or Speed sliders. Lower stability
  permits variation; high similarity can trade away naturalness. Neither extreme
  is a universal realistic preset. Designed voices can be less expressive on v4
  than earlier models; compare supported versions when useful and honor an explicit
  user model choice rather than silently changing it.
- [Delivery prompting](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices)
  covers tags, punctuation and pronunciation. v4/v3 do not support SSML breaks.
  Choose supported cues and check what is actually spoken; do not assume every
  bracketed direction works or that phonetic notation guarantees pronunciation.
- [Remixing](https://elevenlabs.io/docs/overview/capabilities/voice-remixing)
  creates a new variant; it is not a pronunciation patch or guaranteed realism upgrade.

Use [voice.py](../../../helpers/voice.py) through the existing [tool map](../../../tools.md):
`design`, `measure`, `create-voice`, `tts` and `sts` cover the Voice Design workflow
(the never-stock rule means no `voices --shared` casting).
- `design ... --text "<in-character preview>" --guidance 5 --seed 11 --prefix g5-s11`
  writes three previews plus `<prefix>.request.json` (exact request and generated ids).
  It is charged by the preview text's length. Run a second `--guidance 35` round with
  its own prefix.
- `measure <preview>` reports pitch median/p10/p90, range in semitones and pitch breaks
  per second, to compare previews before the user listens.
- `create-voice <generated_voice_id>` saves the chosen preview.
- `tts --model eleven_v4` sends only Stability and Similarity on v3/v4 (Style and Speed
  are not documented there). The word timings never include delivery tags, which v3/v4
  align as words. `--display "<untagged script>"` restores the script's spelling
  instead of stress capitals ("ELEVEN." becomes "eleven.").

Check `/v1/models` and model-specific documentation. For fields with no flag, use
`voice api` with only supported fields; changing a CLI flag does not prove the model
used it. The raw-audio `POST /v1/text-to-speech/VOICE_ID` endpoint can write an
audition with `--out`; record the current cost estimate with `--estimate` and the
existing `--project`. Do not confuse its binary response with the JSON returned by
`/with-timestamps`.

Save the selected voice ID, model, exact tagged input/settings, audio, listening
finding and user verdict in the existing project notes. Retain the untagged script
for captions. An accepted audition is not approval of all subsequent generations;
inspect new speech and the final mix. Promote repeatable findings with their scope
through [learning.md](../../../learning.md), keeping a voice-specific success from
becoming a universal setting.

For source demonstrations and their limitations, see [voice examples](elevenlabs.md).
