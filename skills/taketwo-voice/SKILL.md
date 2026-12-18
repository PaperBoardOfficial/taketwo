---
name: taketwo-voice
description: Cast and direct believable ElevenLabs voices that fit a character and scene, supply audio references to video models, and repair accepted speech. Use for realistic voice generation, flat or robotic delivery, voice/avatar mismatch, expressive dialogue and pronunciation fixes.
---

# Voice

Paths such as `scripts/taketwo` and `helpers/` are relative to the Taketwo folder:
`${CLAUDE_PLUGIN_ROOT}` when Taketwo is installed as a plugin, otherwise two folders above
this skill. Read Taketwo's main `SKILL.md` there first if it is not already loaded.

## Hear the performance before batching

For every new or changed speaking performance, direct the intended emphasis,
phrasing, pauses and opening energy, then listen before expanding production.
This applies to native video speech, designed voices, conversions and authorized
clones. Confidence in the prompt does not make a read exempt.

- **Audio first:** create and listen to directed speech, then inspect one short
  speaking video against that read before generating the rest.
- **Native speech:** generate one focused video audition, listen and inspect the
  whole performance, then continue only when it meets the direction. ElevenLabs
  is not compulsory when the native performance already works.

Use [performance review](references/performance-review.md) to record the reviewed
files and timecoded findings before the batch. If actual listening is unavailable,
obtain it; ASR, plots and opening a player cannot substitute. Respect requested
user auditions without adding a new approval step to every line. Reuse a suitable
accepted performance, but a voice ID alone does not approve a new read.

## Cast a voice and perform the line

**No stock, premade or Voice Library voices.** For a new identity, use original
Voice Design; reuse an accepted character voice when it fits. Follow the brief's
persona instead of defaulting to a polished announcer. The user's everyday-person
preference and its casting examples are in the references below.
Prompt craft, collected examples and the everyday-voice template: [Voice Design references](references/voice-design/INDEX.md).

For a new realistic character voice, or feedback such as "too AI", "basic" or
"doesn't suit her face", read [believable character voices](references/realistic-voices.md)
before choosing a voice or buying a batch. It covers casting, original design
examples, model compatibility and controlled auditions. Match the intended
character and situation; do not infer someone's actual voice, accent or personality
from facial features. Cloning is a route only with explicit user authorization
for their own voice, a voice they have permission to use, or their own synthetic
character. Record that scope in the project; direction and listening still apply.
A human guide recording for speech-to-speech is optional.

Separate voice identity (register, texture, dialect) from performance (intention,
emphasis, timing). Direct what changes during the selected line; "natural and
expressive" alone is not actionable direction. Keep the selected wording intact.
Store directing notes separately, translating only useful cues into the model's
supported controls; delivery tags must not become spoken words or captions.

Cast and direct for the scene: setting, current activity, physical/emotional state,
who the person addresses and microphone distance. Ground exertion, breath, volume
and pacing in the visible action or brief, not the location alone. Preserve the
character's voice identity across settings; change the performance as their state
changes. The reference includes cafe, gym and pool examples and listening checks.

Compare a small number of candidates on the same passage and at comparable
playback loudness. Judge the
opening, the connected explanation and the voice with the approved portrait or
footage. Correct words and a pleasing voice in isolation do not establish a good
character performance. Fix the specific defect, then retain the selected take;
do not reroll indefinitely or add breaths, laughs and rasp to every character.

## Check pronunciation

Include the script's risky names, numbers, acronyms and previously garbled words
in that audition, even when they occur in the CTA rather than the hook. Keep a
small pronunciation note in the project: display spelling, intended spoken form,
tested audio and result. Use supported pronunciation controls or a tested spoken
alias; do not assume a phonetic spelling guarantees the desired sound. Captions
retain the normal display spelling.
Use the selected existing or designed voice; the YouTube MCP/browser can help
find performance examples to study.

## Carry the accepted read into the video

Attach the audio alongside the character/scene references using the video
provider's real input fields. State whether it supplies **voice identity** for new
dialogue or an **exact spoken take** whose words and timing should guide the shot.
Identify the speaker; for conversations, map each voice and turn clearly. Direct
body movement and reactions with the speech.

An audio reference does not guarantee identical words, timing or waveform. Check
the result against the supplied read. Preserve the original track and use it in
the edit when the visible articulation and timing agree.
An accepted voice sample does not approve newly generated speech. Recheck the
risky phrases in the video-model output and again after retiming and final mixing.

## Repair existing speech

Establish what the user has selected: voice identity, wording, delivery or an exact
recording. Choosing a voice does not automatically lock another recording's timing;
an explicitly fixed recording must still be preserved.

- Same words, different voice: speech-to-speech aims to preserve the input's
  performance. When the speaking take already has the right words and acting,
  use **that take's own audio** as the conversion input and the selected voice as
  the target. Keep its picture and performance timing; adjust surrounding cuts and
  captions when permitted. Do not slow a good face performance merely to fit a
  separately recorded voiceover. See the accepted [lender-ad repair](../taketwo-editing/references/timing-and-motion.md#audio-led-lip-timing).
  Do not use conversion to rescue flat acting; direct a better source read first.
  Recheck the converted output for delivery, words, timing and lip sync. For an
  audio-only repair, reuse the accepted picture stream when possible.
  Separate speakers at actual pauses and preserve their first consonants. For
  noisy exclamations or overlapping turns, see the [repair examples](references/performance-review.md#repair-examples).
- Wrong word or pronunciation: create correct audio first and listen to the whole
  phrase at delivery speed. Use an audio splice if articulation agrees; otherwise
  repair the smallest useful lip-sync window, preserving room tone and word edges.
  Do not use Volcengine video-to-video lip sync (`volcengine/video-to-video-lip-sync` on Kie): on a
  two-person lender ad it softened his face and changed his mouth across every shot (user, 2026-10-22: it ruined the
  whole ad; remove it from use). Regenerate the clip or edit around it instead.
- Off-camera narration: replace the phrase under existing footage or a relevant
  cutaway; no lip-sync or video regeneration is needed when no speaking mouth is
  visible. Keep the established voice and check the surrounding joins.
- A whole new performance: consider fresh footage or a cutaway. A successful word
  patch does not establish that full-line mouth replacement will look natural.

Listen for delivery and pronunciation, and inspect joins and lips in motion.
ASR can return the intended word even when it sounds wrong. A user-reported error
or disagreement between transcribers stays unresolved until the exact phrase is
checked audibly; choosing the recognizer that prints the script is not a repair.
If listening is unavailable, retain that limitation and the open defect instead
of declaring pronunciation fixed. Opening a player is not
evidence that the agent heard it. Don't uniformly stretch new speech onto different
mouth timings.

For a concrete example, open only the relevant [ElevenLabs/Filmera reference](references/elevenlabs.md).
Use current provider schemas for model IDs and controls; v3 examples are not v4
settings. Existing tools: [voice.py](../../helpers/voice.py) and
[provider.py](../../helpers/provider.py). Record the chosen voice, exact request,
audio and user feedback in the project's existing notes. Save a short reason for
the casting choice and timecoded listening findings, including what was not heard
or verified. Carry accepted voice choices and unresolved defects into later runs.
