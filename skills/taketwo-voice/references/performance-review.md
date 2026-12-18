# Review a performance before expanding production

Use this for new speech or a material change in voice, delivery or pronunciation.
The read must communicate the thought, suit the character and meet the brief. A
pleasant voice ID, supported tag or accurate transcript cannot establish that.

## Direct, listen, then test the picture

In the project's existing direction notes, name the character and voice, script
passage, scene, intended emotional change, important stress words and useful pauses.
For example, contrasting “you PAID” with “they ADDED” needs different emphasis than
shouting the whole sentence. Choose emphasis for meaning; do not prescribe a
constant pitch, loudness or number of tags. Use the chosen model's supported
controls and listen to the output, since tags do not guarantee a performance.

For audio-first work, direct a read and listen before attaching it to video. For
native speech, make one focused video audition first. Include the hook, a connected
explanation and risky words when selecting representative material. A new accent,
speaker, emotional state or repaired pronunciation may need a different test.
Compare candidates at similar playback loudness so louder is not mistaken for better.

Write timecoded listening findings in the project's review notes: what was meant,
what was heard, which words carried stress, changes in pace or intonation, whether
the opening fits the brief, and any robotic cadence or pronunciation defect.
Name who actually listened and record accepted or rejected. If the user reports a
defect, it remains open until the changed audio is heard; do not label it accepted
because a repair command succeeded. Reusing an accepted performance is fine when
the files and direction remain applicable. A representative audition is not
confirmation of every subsequently generated line.

For a speaking presenter, inspect one resulting clip in motion before batching:
voice/body intention, gestures, mouth articulation, facial transitions and reference
fidelity. Do not repair poor whole-body acting by repeatedly changing only the mouth.
Verify new clips and the final mix again, especially after conversion or retiming.

## Record the check using the existing provider helper

After listening, freeze the reviewed files into a small local record:

```bash
scripts/taketwo run provider record-performance projects/AD/voice/read.wav --direction projects/AD/direction.md --findings projects/AD/check/listening.md --reviewer 'Person or audio-capable reviewer who actually listened' --verdict accepted --out projects/AD/check/performance.json
```

The media can be audio or a pilot video with audio. The direction file should
contain the reviewed script passage and performance scope; the findings file holds
the timecoded observations. The record stores their paths/hashes, reviewer, time
and verdict. It does not run a listening model. Use `--verdict rejected` to retain
a failed review; it cannot unlock production. Keep earlier records and create a
new one when the media, direction or findings change.

New provider submissions declare their speech scope:

| Declaration | Use |
|---|---|
| `--speech none` | Image or non-speaking footage, including B-roll beneath separately reviewed narration. Do not use it for generated dialogue. |
| `--speech pilot` | A focused native-speech audition whose delivery is not yet verified. This is not a label for every clip in an unreviewed batch. |
| `--speech reviewed --performance projects/AD/check/performance.json` | A request backed by an applicable accepted listening review, including the first audio-led video pilot. Repeat `--performance` for separate speaker reviews. |

These flags stay local; the provider still receives its exact documented request.
`--dry-run` performs the same checks without a reservation or API submission.
Missing, rejected or stale reviews stop before credits are reserved. Known still
outputs need no speech declaration unless a spoken script is bound; requests with
no output path need an explicit declaration because their media type is unknown.
Polling existing receipts never requires a new review or resubmits work.

The helper verifies recorded evidence and unchanged files, not whether the reviewer
really listened, whether the direction suits this request, or whether a plain
prompt actually contains speech. It cannot police an agent falsely declaring
dialogue as `none` or a full batch as pilots. It does not compare provider prompts
semantically with the direction file. The agent must keep the record's scope
accurate and inspect the generated result. New speech or changed context is not
covered merely because an old voice sample exists.

## Repair examples

- **Three-checks report, supplied 2026-10-22:** flat native video speech was converted
  to a cloned identity after eight clips had been generated. This is the user's
  supplied account, not an independently inspected spend audit. The transferable
  failure is batching unheard delivery and expecting conversion to add acting.
- **Pool turns, 2026-10-14:** an overlapping “Dunk” took the contestant's converted
  voice. Separate speakers at real pauses; that case needed at least 25 ms before
  the next speaker's onset. Treat it as a case observation, not a universal margin.
- **Noisy exclamations, 2026-10-14:** “How?!” mixed with a noodle squeak converted to
  “Hell!”, “Cheers!” and “Cheerio!” across three seeds. Use a directed exact line
  at the mouth onset or an off-camera line, rather than repeated blind conversions.
- **Lender ad, review-site name:** ASR printed the intended spelling while the user heard
  “Trustpilor”. Neither transcription agreement nor a completed splice verified it.

These earlier examples were moved from the live skill so their context stays
available without becoming mandatory staging or timing rules.

ElevenLabs describes Voice Changer as preserving the source's tone and delivery:
[official guide](https://elevenlabs.io/docs/eleven-creative/playground/voice-changer).
Its [emotion guidance](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-to-produce-emotions)
also distinguishes contextual direction and tags from guaranteed output, and
notes that monotone cloning samples can limit expression. Read 2026-10-22; check
current model controls when generating. A fresh directed read is the fix for a
poor performance; conversion alone is not a reliable substitute.
