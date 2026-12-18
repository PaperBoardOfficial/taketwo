# Voice examples

Collected 2026-10-10; targeted X/browser and official-doc research updated
2026-10-15. Posts, attachments and sampled frames were inspected; demo audio was
not auditioned. These are examples to adapt, not validated Taketwo recipes. Keep
model versions separate and verify controls in current provider docs. For casting
and realism decisions, use [believable character voices](realistic-voices.md).

## Voice design

[Rourke Heath's v4 walkthrough](https://x.com/rourke_heath/status/2108216891365875894)
(2026-10-08, sponsored) separates voice design from directing dialogue. At 46 s a
partial prompt describes a female speaker, a colloquial British accent and
expressive delivery. The full design settings are not disclosed.

Original, untested example: “An adult female voice with a warm lower register,
a slight husky texture, clear American English and conversational confidence.”
Adapt the voice identity to the brief; direct each line's emotion separately.

## Performance direction

[Official v4 demo](https://x.com/ElevenLabs/status/2104572133636731068)
(2026-09-28) shows inline reactions such as `[exhaling]` and `[chuckling]` in a
performed passage. Borrow selective placement, not its theatrical style.

Original direction to the agent, not words to speak: “Open with conviction, stress
the consequence, then settle into a clear explanation to one viewer.” Translate
that into the chosen model's controls without rewriting the selected speech.

[Sergio Gil's comparison](https://x.com/seergioo_gil/status/2070839221967884336)
and [complete direction prompt](https://x.com/seergioo_gil/status/2070839226237673957)
(2026-06-27) use **v3**. His app converts prose style instructions into tags and
compares style on/off. It is useful as a method; the emitted tagged script and
settings are not fully disclosed.

[Sergio Gil's v3/v4 comparison](https://x.com/seergioo_gil/status/2109063932002631759)
(2026-10-11, inspected on X 2026-10-15) pairs the same passage with v3 robust/no
tags and v4 creative/tags. The latter directs a restrained storyteller with
different emotion around the cold and warmth, and pauses around reveals. His app
translates the direction into tags. Model, settings and direction all change, so
this is an example of passage-specific acting direction, not a controlled test of
v4 or proof that one slider produces realism. The complete emitted request is not
disclosed. Preserve that distinction when adapting the method.

## Pronunciation and dialogue

[Official v4 post](https://x.com/ElevenLabs/status/2104572136698560647)
(2026-09-28) announces IPA support and multi-speaker improvements. Its commentary
demo is not a pronunciation before/after test. Use
[current guidance](https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices)
for syntax, audition difficult phrases and inspect speaker turns. Audio cannot
correct visual eyelines.

## Audio references for new video

Filmera's [Ace vs Natsu P214](../../taketwo-filmera-references/references/prompts/fm-f502c799bf0f8e35.md)
assigns `@Audio1` to the host's vocal timbre. Its
[saved take](../../taketwo-filmera-references/references/templates/ace-vs-natsu-two-fire-users-collide.json)
at `/nodes/48/takes/0/snapshot` names Seedance 2.5 and attaches actual audio.
The record does not identify ElevenLabs as the audio source or prove exact timing.
Our own ElevenLabs recording can fill that input role.

[Kie's Seedance 2.5 docs](https://docs.kie.ai/market/bytedance/seedance-2-5), checked
2026-10-10, expose `reference_audio_urls` in multimodal reference mode, separate
from strict first/last-frame modes. Upload the selected audio, map its speaker
and purpose, and follow the current schema. A token in prose alone is not an
attachment. Keep the project's 9:16/720p output and fit the measured read.

## Performance transfer and repair

[Official speech-to-speech demo](https://x.com/ElevenLabs/status/1757436224959058087)
(2024-02-13) and [Voice Changer skill announcement](https://x.com/ElevenLabsDevs/status/2050244770140680405)
(2026-05-01) show converting a performed read into another voice. This is a
conversion route, not a v4 TTS model ID or a way to supply missing words.

Local lessons: one grocery-ad repair failed while its replacement audio still
mispronounced the word; two corrected readings and short lip-sync repairs were
later accepted (2026-09-26). Sarah's Riley audio was accepted, but full-line mouth
compositing introduced moving glitches (2026-10-07). Preserve that distinction.

The detailed source captures and four demos stayed in a local research project;
the public links above are enough to follow this guidance.
