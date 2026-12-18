# Read the mechanism, then reproduce its effect

Use this for close reference matching, including subtle motion and finish. Choose
the relevant observations; this is not a requirement to add every technique to an
ad. The result belongs in the existing project notes and shot plan, not another
mandatory planning system.

## Inspect changes at the scale where they happen

Overview frames locate scenes. Sequential frames reveal entrances, exits, holds and
reversals; native-cadence strips reveal a brief glint, overshoot, flash or occlusion.
Inspect before, through and after the event. Read the surrounding sentence and
listen when available to identify its emphasis. Use actual source timestamps and
frame indices, not a crop's reset clock. Split sheets so expressions and small
effects stay legible. Source resolution and missing audio may limit conclusions.

Cut detection misses an object transforming inside one continuous shot, and can
mistake a flash or text entrance for a cut. Follow the image through the whole ad;
do not analyze only the opening or the detector's proposed boundaries.

## What to resolve

| Layer | Questions that change the adaptation |
|---|---|
| Story and persuasion | What question opens the loop? What changes the viewer's understanding? Is the visual literal, a metaphor, contrast, exaggeration or joke? What closes the loop, and how does the product earn entry? |
| Physical setup | Which conversation or location does this shot belong to? Who faces whom? Track eye height, camera side, bodies, props and actions across returns to that setup. |
| Composition and attention | Where does the eye land? What remains on screen as the next idea arrives? What is foreground, subject and background? How do scale, negative space, text and contrast preserve hierarchy during a busy moment? |
| Motion | Separate subject action, camera movement and overlays. Describe anticipation, acceleration, contact, overshoot, secondary motion and settle where observed. Does the camera move relative to layers, or does the entire flat frame scale? |
| Handoff | What leaves, stays or becomes the next image? Follow position, shape, color, scale and direction through a match cut, foreground wipe, morph, zoom-through, hard cut or dissolve. A technique name is useful only with this behavior. |
| Material and light | Brush texture can coexist with dimensional shading. Check rim light, reflections, moving specular highlights, localized glints, bloom, focus and shadow contact. A reflection following an object differs from a sparkle overlay or a whole-frame flash. |
| Rhythm and type | Map meaningful entrances and changes within shots, overlap between layers, pauses before reveals, word-by-word type builds, reading holds and the relative speed of each section. Don't reduce density to the number of cuts. |
| Sound and performance | Track narration stress, pauses and emotional changes; note how music and particular effects support an action. Inspect or listen to voice-plus-effects at the payoff, not just the isolated stems. Mark unheard qualities unverified. |

Use the real term when you can identify the mechanism. If uncertain, describe the
visible behavior and test it; don't invent a confident label or claim to know the
creator's software, generation model or exact workflow from the finished image.

## Turn observations into decisions

For defining mechanisms, record a short row:

`source interval | observed action and purpose | adaptation | implementing asset/request/layer | output check`

The check must describe something observable. For example, "blueprint replaces
the street while the shoe remains the visual anchor" is testable; "premium,
dynamic transition" is not. Where the new script changes the subject, keep the
mechanism's storytelling function rather than copying unrelated objects.

Use stills for identity, composition, materials and light; use video or local
animation for time-varying motion; bind typography and reveals to actual narration
timing in the edit. Plan a transition's outgoing and incoming states together.
Do not assume two separately successful scene generations will join smoothly.

Global prompt constraints deserve particular care: "no shine", "static camera",
"no people" or "no cuts" can erase defining features. Some are useful for an
individual layer or shot; give them that scope instead of imposing them blindly
on the whole production. A matte illustration can still have a reflective object.

### When the camera carries the story

Describe the move as a route through the scene: start and end framing, direction,
height, foreground occlusion, changing perspective/relative layer motion, speed
and the reveal it serves. A rapid scale-up, a blur hiding a cut and a camera
passing a foreground object can all feel fast while producing different results.
Infer only the visible behavior; the reference may itself use compositing.

Carry that route into the selected shot request and its actual attachments, then
inspect the generated move and the retained edit interval. Check neighboring
shots' departing/arriving directions. Read the production skill's drawn-path route
when a diagram could help. Do not replace requested travel with "slow push-in" to
make independently framed shots easier to generate, or assume arbitrary 8–12 s
takes will match a reference with much shorter visual beats.

**Retail-brand clone, 2026-10-14:** analysis identified a descent through steel into
a factory, but the adaptation requested a slow chamber push and a locked gavel
shot, then joined them with a 2D downward blur. Its detailed review repaired layout
and claims while missing that creative substitution. The opening illustrates why
both raw take and edit matter: the model first pulled backward despite a rush-in
prompt; the edit skipped that section and kept later forward motion. Neither the
prompt nor a movement score alone describes the delivered result. Exact-text page,
phone and CTA assets could have been composited into moving scenes rather than
defaulting to flat graphic intervals. Text accuracy and dimensional motion should
be solved together where the brief needs both.

## Evidence from two different clone failures

**Sneaker-brand explainer → lender ad, October 2026.** The first plan described a painted
storefront, diagrams and documents but underspecified the moving visual argument.
Native frames around 5.5–6.1 s show paper/blueprint taking over the street while the
shoe stays recognizable and the scale demonstration appears. Around 20.0–20.4 s,
the large "SCIENCE" type passes through brief color changes before the TV scene.
Around 38.0–38.5 s, the refund figure lunges forward with blur and light rays; the
ending returns to the desert and ignites the money pile, making "burned money"
literal. Those are distinct actions with narrative jobs, not interchangeable wipes.

A useful adaptation could preserve an object across a transition into a loan
diagram, exaggerate the burden of add-ons, and return to an opening prop for the
payoff. It still needs accurate product claims. This does not mean all explainers
need one absurd gag per sentence. The reference also uses readable holds and cuts.

The first requests explicitly banned specular shine; the later treatment restored
depth and glints. User acceptance of a style frame did not establish that the full
ad's motion matched. The later visually praised version still needed sound repair
because effects covered narration, and an unnecessary red-card transition was
removed. More effects alone did not define success.

**Street-interview ad, October 2026.** Adjacent shots came from two conversations:
host and glasses guy seated; host and woman standing. The clone flattened that
structure. After restoring it, a reviewer still accepted the guy's upward gaze
because the microphone entered from the correct side. Both the horizontal direction
and vertical gaze had to be checked against the shared setup, on the actual take.
This is the same underlying failure: a correct description did not become a complete
output comparison. It does not imply that every interview must use level eyelines.

## Prove fidelity before multiplying cost

Test the uncertain defining behavior, not merely the easiest or prettiest shot.
A representative short sequence should include the handoff or interaction that
might fail. Local blocking, keyframes and existing footage can settle many choices
before paid generation. Reuse successful test footage in the final ad.

Compare the proposed style, coverage and timing with the source before batching.
For an explicit must-match feature, name the tested output and observed result
before expanding shots that depend on it. If it is missing or unverified, the next
paid action is its focused test or correction, not the dependent batch. A style
frame, a prompt, or a future intention to add effects does not satisfy this check.
If a longer script or budget makes the intended density infeasible, resolve that
specific tradeoff within the user's constraints; do not quietly hold stills longer
and call the result equivalent. User-approved wording or stills certify that choice,
not all other aspects of the film.

At review, align equivalent narrative beats and check each defining mechanism
against the output. Record matched, intentionally adapted, missing or unverified,
with the relevant frame interval or audio evidence. Name the largest remaining
difference before delivery. Retest the changed part and its neighboring joins.
Give a reviewer the original user requirements and reference as well as the export;
a layout/claims-only review cannot establish creative fidelity. A materially
missing requested mechanism remains a failed clone criterion even if the ad is
otherwise attractive. Keep that distinction in the delivery verdict.
Then look again from source to output without relying on the checklist: which
important source behavior did the plan omit entirely? This catches a tidy execution
of an incomplete analysis. Describe the largest remaining differences candidly.

Pixel differences, cut counts and optical flow can locate quiet or abrupt regions.
They cannot count meaningful story events or grade creativity: grain, flicker and
a continuous zoom can make a static composition appear busy numerically. Measure
the source and candidate the same way, then inspect the flagged intervals. No
universal still-time percentage, transition quota or self-score certifies a clone.

These checks aim to avoid preventable full-version rework. They cannot guarantee
perfect first-sample output from a stochastic generator or replace unavailable
listening with transcripts.
