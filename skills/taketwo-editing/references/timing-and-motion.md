# Timing, movement and mix: observed failures

Read the relevant section when diagnosing one of these failures. These are existing
Taketwo observations moved out of the skill entrypoints; their measurements apply
to those cases, not every shot. Keep the live rules short and test actual output.

## Diagnose an editing defect

Compare the same short passage in the raw take with its own audio at native timing,
the user's preferred export, and the current delivery. Confirm which EDL or render
script actually produced each version; a stale edit file can undo an accepted fix.

- If the raw performance works, identify what the edit changed: source-frame clock,
  voice timing, cut boundaries, compositing or playback. Inspect repeated frames,
  speed changes, backwards sampling and holds caused by exhausting a take. A moving
  background can hide a held face from whole-frame measurements.
- Distinguish a literal held frame from cadence, slowed gestures, a long speech
  pause or an awkward cut. Normal frame-rate conversion can repeat frames; zero
  detected holds or zero player-dropped frames cannot prove natural motion. Inspect
  the passage in motion and state any playback/listening limits.
- Establish what is fixed by the brief. If good native speech needs another voice
  identity, consider converting its own audio while retaining its performance
  timing. If the exact recording must remain, choose picture coverage that serves
  it. If the source itself is defective, repair or replace that source within the
  user's authorization. Cutaways, retiming and regeneration remain choices for a
  demonstrated need, not automatic steps in every repair.

Test the smallest changed passage with its neighboring joins before another full
render. After a user rejects a repair, revisit the source and the causal assumption
before the next attempt; do not stack compensating effects onto a disproven approach.
Record what the comparison establishes and what remains open in `project.md`.
Metrics and a critic's technical verdict do not override the user's reported defect.

## Speech seams and frame clocks

- A news-style edit drifted three frames from lips and graphics by 76 seconds because
  segment durations accumulated fractions of frames (2026-10-14). Give segments
  whole frame counts and use the same clock for voice and layers. Inspect exact cuts.
- A recognizer ended “$2,500” 0.6 seconds before “dollars” finished. Another trim
  treated a 70 ms dip inside “qualify” as the word's end (2026-10-14). Both clipped
  speech. Find a genuine pause in the waveform and listen across it; roughly 150 ms
  quiet was useful in those cases, but a universal silence threshold cannot identify
  sentence boundaries or replace listening. Preserve meaningful breaths and reactions.

## Shudder and screen tracking

Shudder reached the user in three news-style edits (2026-10-14). Distinguish causes:

- Integer stepping from `zoompan` or whole-pixel paste/resize on moving stills,
  logos and cards: use one float affine or box resample per frame.
- Source wobble enlarged by a crop: stabilize against a fixed object before reframing.
- Repeated frames when conforming 25 fps to 30: inspect native cadence; preserve
  source frames or test interpolation for artifacts rather than assuming it helps.
- Short repeating grain: use fresh grain per frame instead of an obvious short loop.

Run `motion` per segment; a speaker, scrolling screen or sliding layer can itself
trigger measurements, so compare a fixed-object `--patch`. Stills do not show shudder.

For a phone insert, rounded-corner extreme points wobbled by up to 32 pixels. Fit
the straight screen edges, intersect them and smooth only enough to remove noise.
Insert UI captured at the visible browser size, align the control with the actual
fingertip and change the screen as the finger lifts. Inspect the corners through
motion; the user's report was “the brand image imposed on the phone is a bit
buggy” (2026-10-14).

## Speech masking

A full-level splash at a cut hid “him” in “Dunk him!”; a 0.2-second fade of the
incoming sound repaired that case (2026-10-14). Check the final word before a loud
cut as well as words during it. Another added gasp sat 6.5 dB above the next line
until section-level evidence caught it (2026-10-15). Keep useful reactions but
retime, reduce or duck competing audio, then listen to the mixed phrase. Whole-ad
loudness and matching ASR can both miss local masking.

## Physical action

Seedance floated a pushed man for 0.6 seconds before the pool impact (2026-10-14).
Asking for impact within half a second reduced but did not remove the problem.
A motivated cut from tipping backward to the splash is an alternative when the
reference permits it. This is a targeted construction choice, not a requirement
to cut every fall or abandon a defining continuous camera move.

## Generated face softness

Seedance 2.5 talking heads at 720p came back about three times softer than their start
frame: face detail 49-66 against 149-153 (Laplacian variance with the detected face
resized to 256 px), and the user said "his face looks blurry" (three-checks, 2026-10-21).
ffmpeg `cas=strength=0.9` on the clips measured 139-157 with no visible halos in 1:1 crops;
the delivered edit used 0.6 as a grade so skin texture was not exaggerated. A sharper
start image alone did not survive generation; measure the take.

## Talking-head gaze and distance

On a locked-off talking head, "a quick glance up to the side as if remembering" became a
full eye-roll to the ceiling held for about a second, and "leans in" plus "autofocus
breathes" refocused the shot: background detail halved and the face softened for the
last 2.7 s (three-checks test clip v1, 2026-10-21; user: "why there is some degrade of
the video and why he looked upwards for a long time"). Writing eye contact ("tiny drifts
off the lens and back, never looks up") and a fixed seated distance as constraints fixed
both in the next take.

## Audio-led lip timing

Voice identity, performance and the timing of a particular recording are separate
choices. Preserve the user's actual selection. When a good native take contains
the right words and acting, changing its voice can be simpler than changing its
motion to fit a separately timed read. Test one conversion using the take's own
audio and the existing authorized voice; check words, timing, pronunciation and
the surrounding mix. Conversion is not guaranteed to preserve these, and cannot
substitute for an explicitly required exact recording or rescue poor acting.

**Two-person lender ad, 2026-10-22–23:** Seedance 2.5 did not retain the supplied read's timing.
The "No way" take spoke faster than that read. Word-anchor warping ran parts of its
picture at 0.4x; moving the mismatch into the voice made the line 34% faster than
the approved read. Later lip-sync changed the face, and cutaways/pause edits still
did not satisfy the user. Small lip-error and duplicate-frame counts had repeatedly
been mistaken for evidence that the edit felt natural.

The user then inspected the untouched take: "the clip i s perfect". The successful
route kept that picture at 1x and let the edit fit its native timing. V10 used its
own audio; v11 converted that audio to the same existing clone used elsewhere in
the ad (`eleven_english_sts_v2`, one line). V11 copied v10's encoded picture stream
unchanged. Its converted word onsets differed by at most 0.02 s in transcript timing;
the user subsequently accepted the result: "the video is perfect now". Those
measurements supported the timing check; the acceptance came from the user.

A separate "So… how" complaint was ultimately addressed by the user's requested
removal of "So" and its pause. Do not assume every perceived freeze has the same
cause or needs voice conversion. The earlier 0.85x speed floor and default-cutaway
recommendation were unsuccessful hypotheses, not reusable acceptance criteria.

The case's media and provider receipts stayed project-local; the diagnostic
guidance above does not depend on those files.
