# Build from narration; judge the exported explanation

## Turn the beat into instructions another agent can execute

Use the project's existing scene notes. For each important beat, record:

- The spoken line and measured cue that triggers the action.
- What the viewer should understand, and the source behind any factual graphic.
- The input layers, transparency, shared anchor and front/back relationship.
- Starting state, movement, readable landing and next-scene handoff.
- Which observed source technique it adapts, including source interval when known.
- What would visibly falsify the plan: floating feet, unreadable number, cut-off
  reveal, flat zoom where depth was required, or a transition hiding the key word.

This is a directing note, not an instruction to fill out a large fixed schema.
The useful specificity is “the upper page slides behind the clipped lower lip,
then its highlight reaches the charge on that spoken word,” not “make it dynamic.”

Record/accept narration before final timing. Word timings can locate cues; listen
to establish pronunciation, emphasis and pauses. An existing accepted voice track
can be reused. Never silently substitute a silent fallback for a narrated brief.
Do not extend every scene by a fixed historical one-second pause or change speech
speed simply to fit a preconceived template. Fit the visual argument to the real
performance; simplify secondary content when it cannot be read in that time.

## Worked directing example: an illustrated receipt

This is a **new adaptation**, not a tested archived film or a claim about a real
company. Narration: “The price looks simple. Then these extras appear. Compare the
total before you decide.” Use an explicitly illustrative receipt with example
amounts, or replace it with verified evidence. No image/video generation is needed.

Suppose the accepted voice places “extras” at 2.1 s, “total” at 4.7 s and its final
word at 6.6 s. At 30 fps these cues are frames 63, 141 and 198. A possible 225-frame
sequence is:

| Frames, end exclusive | Picture and purpose |
|---|---|
| 0–39 | Receipt already identifiable; camera makes a modest grounded approach. Hold the original price where the viewer can read it. |
| 39–78 | Two paper rolls separate around a clipped insert; its extra-charge rows are exposed on frame 63. Keep the receipt's front lip above the insert. |
| 78–120 | Settle the insert. Move a marker over the two relevant rows, with enough time to see what changed. Avoid new unrelated labels. |
| 120–156 | Slide a comparison panel into the space opened beside the receipt; the total resolves on frame 141. Equal units and scale make the comparison honest. |
| 156–198 | Keep both initial and final amounts visible while the narrator states the decision. A restrained paper drift supplies depth, not a competing event. |
| 198–225 | Let the last consonant finish and the comparison read. Carry room tone or the resolved music bed to the end. |

This timing assumes the supplied cue times; replace them with the actual audio.
If the text cannot be read, remove a secondary row, enlarge it or grant a longer
hold. Do not shrink every element or accelerate the narration to save the plan.
One quiet paper movement can support the reveal; a whoosh landing on “extras” must
not mask that word. Evaluate the transition both with and without the effect.

An asset prompt, **only if a missing illustration needs generation**, can describe
one isolated object: “Front-facing photographic paper roll, vertical cylinder,
consistent soft upper-left light, full object within frame, natural paper fibers,
no lettering; match the supplied scene's material and palette.” Request a suitable
transparent/plain background according to the provider's current capabilities,
then inspect and prepare its mask. Exact copy, amounts, chart geometry, camera
movement and timing belong in the composition. Do not buy an entire video to
animate a card that code can move faithfully.

## Keep implementation small and reproducible

Use the current tool already suited to the project. `helpers/compose.py` provides
Taketwo's EDL, overlays and project-local custom drawers; read its current docstring
before adding a drawer. Declare source/font/texture files in `cache_dependencies`
so cached renders invalidate when those inputs change. Keep a custom sequence's
editable source, assets, cues and result together in its project. This skill adds
techniques, not a new service, runtime or required package.

If working in HyperFrames, follow the installed current HyperFrames skills for
composition and animation contracts. If working in the old Remotion kits, inspect
their actual version/API before adapting code. The archive's JavaScript shows
the mechanism, not guaranteed compatibility with today's runtime. For either:

- Use integer frame boundaries and half-open intervals `[start, end)`; at 30 fps,
  time is `frame / 30`. Derive adjacent scenes from the same boundaries rather than
  repeatedly adding rounded decimal durations.
- Evaluate visual state from time/frame and fixed seeds. Test direct seeking and
  backward seeking as well as linear playback. A callback that increments an
  offset or reveals a layer once can work in preview and fail in parallel render.
- Give each scene its own IDs/filter IDs and scoped selectors. The old shared
  `#weave` implementation could animate another scene when hoisted globally.
  Scope raw DOM queries as well as animation selectors: an animation context
  does not automatically scope `document.querySelector` or `getElementById`.
  Reset blur, masks and visibility explicitly outside their active windows.
- Separate static and animated transforms where the animation engine rewrites
  the transform property. The template puts the shadow's fixed flip/skew on an
  inner layer and its animated scale on a parent, preserving both operations.
- Freeze fonts, image files, data and masks locally before export. Do not fetch
  fonts/data or use wall-clock randomness while rendering a frame.
- Reflow historical 1080x1920 layouts for the current 720x1280 contract. Setting
  only a width option is insufficient: several old builders still hard-code
  coordinates, text sizes and plot positions for 1080. Use a coherent design scale
  or recompute layout, then inspect final-size type. Landscape practice kits need
  a new arrangement, not a narrow crop of their axes.
- Keep visual-only changes on the accepted audio and vice versa. Reuse source
  assets and the existing cache instead of generating replacement performances.

## Reuse choreography with different content

One earlier experiment used a single construction for two different brands:
matching front/back plates, a subject-derived shadow, grounded parallax and
staggered type. A small build script substituted values from one JSON file per
brand into the scene. This is a concrete example of content changing independently of motion.

For compatible variants, parameterize the actual asset paths, text, accent and
cue times in the project rather than copying and editing whole compositions.
Recheck new crops, masks, word lengths and anchors: a taller subject or longer
headline can break a previously good layout. Reuse the mechanism when it fits the
new visual argument; do not make every brief inherit the same storefront template.

## Review the mechanism, the story and the sound

First inspect the representative sequence at final resolution. Compare the actual
reference and candidate at equivalent events: initial composition, anticipation,
maximum motion/occlusion, landing and reading hold. Sampling every second is not
enough for a ten-frame transition. For suspect intervals, inspect consecutive
frames and playback at native cadence. A contact sheet shows layout; it cannot
prove smooth motion or an audible phrase.

Then review the full export in context:

| Check | Evidence to look for |
|---|---|
| Explanation | A first-time viewer can say what changed and why the next scene follows; the CTA follows the argument. |
| Visual grammar | Defining reveals, depth relationships and focal handoffs survived assembly and trimming. Grain and zooms alone do not pass a clone. |
| Layer construction | No cut-out fringe, floating anchor, detached shadow, doubled container seam, empty corner or clipped blur. |
| Reading | Important labels fit and remain understandable at phone size; highlights track the text; qualifiers are not hidden by motion. |
| Data | Counts, scales, map positions, units and final numbers agree with the frozen sources; animation has not changed their meaning. |
| Timing | Consecutive frames around cuts and every effect entrance/exit show no blank flash, stale overlay or premature caption. Meaningful holds remain. |
| Finish | Print detail survives compression without crawling, crushed faces or muddy small text. Compare a clean version if the grade hides defects. |
| Sound | Actual final mix: first syllable, joins, emphasized words, loudest transitions and final consonant remain clear. Transcription/loudness alone cannot establish this. |

Use `helpers/review.py` for frames and aligned audio evidence and the existing
compositor's two-pass mastering. Do not rebuild separate verification machinery
for this style. Whole-film loudness can pass while a single paper slam masks the
payoff. Duck, move or remove the specific effect and listen again to that mixed
interval. Keep deliberate reaction/reading pauses rather than cutting them because
they produce a low motion score.

If a requested reference move is still absent, repair or explicitly identify that
gap; a successful export is not an aesthetic pass. Record the actual inspection
scope: selected frames, native playback, listening, technical measurements and
user approval are separate forms of evidence. Do not report unperformed checks.
