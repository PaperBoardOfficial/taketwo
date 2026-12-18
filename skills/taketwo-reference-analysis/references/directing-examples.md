# Find an example by the directing problem

Use this for a close clone's defining techniques, a method you have not demonstrated,
or a previously missed requirement. Start with the relevant row, then read that
original prompt and the inputs needed to understand it. Do not read every row's
sources. The user's reference defines the target; these examples help implement it.

Most selections are based on inspected **prompt text**. The Vox row also includes
source-code and selected-frame inspection. Neither establishes comparative render
performance. A prompt source's JSON retains saved takes, attachment roles and
output URLs. If
selecting an example for its visual result, inspect that output too; an impressive
prompt is not proof that its render obeyed it. Source defects are noted below.

## Starting points

Choose by the unresolved part of the shot. **Motion references** explain an
individual technique's mechanics; **Abdul** supplies performance and physical-cause
examples; **Filmera** supplies staging, continuity and reference-construction
examples. Their coverage can overlap. Read one first, then add another only if the
shot needs it; none replaces the production or editing workflow.

| What the shot must do | Read first | What to extract, and what it does not establish |
|---|---|---|
| A named camera move, focus pull, graphic animation, time effect or edit join needs precise mechanics | [Motion and cinematography references](../../taketwo-motion-references/SKILL.md), then the selected full English prompt/code or linked Melies page | Identify what changes, what holds, timing and visible depth/edit cues. Motion Prompt supplies local source specifications; Melies supplies local use-case, direction and inspection summaries with source links. These do not establish acting, shared staging or successful provider generation. |
| Still-image documentary needs layered depth, foreground occlusion, paper reveals, charts or map travel | **Vox-style techniques**, [Vox-style skill](../../taketwo-vox-style/SKILL.md) | Separate subject, foreground, mask, type and camera behavior; time the reveal to its explanatory word. The skill distinguishes sampled renders from untested adaptations. This is dimensional collage, not evidence of articulated acting or a camera revealing unseen surfaces. |
| Animated characters act with their bodies; a mascot/explainer feels alive; physical comedy builds to a reaction | **Grandma/granny and chef**, Michelin [P038](../../taketwo-filmera-references/references/prompts/fm-aff863de0aacffad.md); [sheets, storyboard and saved takes](../../taketwo-filmera-references/references/templates/michelin-masterpiece.md) | Intention becomes posture, hands and reaction; squash-and-stretch and smear frames belong to fast actions; a transferred hat persists; pace changes around a deliberate hold. This is not a continuous-camera recipe. |
| Camera follows an action through space: side tracking, whip pan, overhead route, low-angle launch, orbit | **Pizza delivery**, [P164](../../taketwo-filmera-references/references/prompts/fm-168c7deab0b5f35b.md); [preceding video and takes](../../taketwo-filmera-references/references/templates/piizza-delivery-animation.md) | Each viewpoint serves a different physical action, with moving subject, foreground and landing. The prompt continues `video_1`; don't omit that dependency. Its separate shots do not prove a seamless fly-through. |
| One camera route must connect exterior, interior and a reveal with several actors | **Mulberry Boys**, [P284](../../taketwo-filmera-references/references/prompts/fm-4a8cbdee37e1b3f3.md); [input roles and source limits](../../taketwo-filmera-references/references/templates/mulberry-boys-30s-one-take.md) | Connected street/window/room/car views, actor activity during travel, a prop planted before its payoff and changing acoustic perspective. Four character sheets support the same spatial story. Prompt evidence only; verify continuous geometry and reconcile differing sheet drafts. |
| Travel through a still image as a dimensional space, then loop back | **Painting journey**, [Abdul's image and video prompts](../../taketwo-abdul-shakoor-references/references/threads/2109625040551755934.md), posts 3–4; [Last Supper rear orbit](../../taketwo-abdul-shakoor-references/references/threads/2110709089710088537.md) | Near objects pass the lens; hidden sides, parallax and focus transfers establish depth while the subjects stay still. Check clearance for the rear orbit. Exact loops and geometry are unverified; the earlier example's request and media aspect ratio disagree. |
| Track one object through a physical process with two performers | **Pizza kitchen**, [Abdul's prompt](../../taketwo-abdul-shakoor-references/references/threads/2108923765552009480.md), post 2 | Launch anticipation → object-follow tracking → material changes → shared payoff. The middle shot is continuous; the whole film is not. Its dialogue-free, music-forward sound must change if narration is added. |
| Camera movement demonstrates the line, then a second person enters a selfie | **Beach selfie**, [Abdul's sheets, first frame and video](../../taketwo-abdul-shakoor-references/references/threads/2111105993384022253.md), posts 3–6 | Assign phone/free hands; physical approach, tilt and turn show skin, light and environment. Stage the interruption and mutual reaction. Source has duplicated prose, wardrobe conflicts and a missing fourth reference; resolve before adapting. |
| Freeze the action while the camera inspects products, then resume the interrupted event | **Falling for Fall**, [P289](../../taketwo-filmera-references/references/prompts/fm-1de5439be1891346.md); [product sheets and music cue](../../taketwo-filmera-references/references/templates/falling-for-fall-starbucks-ad.md) | Give actors, particles/products and camera separate motion states; tie each close-up to a product detail and temporary title. Source has a 12s prompt, 15s takes and a differently timed music scratch; reconcile, don't copy the timelines together. |
| A transformation or physical gag needs explicit before/after states | **Porsche**, [car state sheet](../../taketwo-filmera-references/references/prompts/fm-668703d5a3d82542.md) and [case](../../taketwo-filmera-references/references/templates/porsche-commercial.md); **Static Shock**, [reaction sequence](../../taketwo-filmera-references/references/prompts/fm-3e90e6a1f34ac7e7.md) and [case](../../taketwo-filmera-references/references/templates/static-shock-baby-and-bichon.md) | Supply the changed surfaces/shape, the cause of the change and its persistence through later reactions. Sources have conflicting drafts/timings; neither proves a clean rendered transformation. |
| Coverage must preserve obstacle geometry, impact and a performer's changing physical state | **Night Obstacle Run**, [P302](../../taketwo-filmera-references/references/prompts/fm-fe42ac05bca2799f.md); [course and dry/wet sheets](../../taketwo-filmera-references/references/templates/night-obstacle-run.md) | Establish the course, hold the critical action angle, show the reaction and carry state forward. The PA announcer is distinct from participant reactions. This is hard-cut coverage, not continuous camera travel. |
| A fly-through, dive or route is hard to communicate in words; an annotated image could clarify it | **Dragon Ride**, [drawn motion paths](../../taketwo-filmera-references/references/drawn-motion-paths.md) → P235, actual marked image and saved binding | Distinguish camera route from subject route, direction, viewing angle, speed and destination. The source couples a dragon's route to a riding POV; arbitrary independent camera orbits remain an adaptation. Check the provider's supported reference mode. |
| A moving viewpoint must have physical cause, inertia, parallax and continuity across a handoff | **Thrown phone and dragon**, [Abdul's two-shot sequence](../../taketwo-abdul-shakoor-references/references/threads/2092203478378856509.md), posts 6–7 | A hand-held camera is thrown; the next shot inherits its fall, lands and later moves under a blast. Borrow cause, departing/arriving state and scale cues. Do not inherit the knight, phone look or violent movement for an unrelated film. |
| People must address each other coherently in a street interview, podcast or cinematic conversation | **I, Robot**, master staging [P075](../../taketwo-filmera-references/references/prompts/fm-a3a7b7124141c056.md) and coverage [P076](../../taketwo-filmera-references/references/prompts/fm-0d8b8dd911215b20.md); [input record](../../taketwo-filmera-references/references/templates/i-robot-ai-automation.md) | Shared positions and camera side determine close-up gaze and listener responses. Separately reconstruct any intercut conversations from the user's video, including vertical eye height. Source mentions a fourth staging input absent from inspected saved takes: attach and verify your own coherent setup. |
| Product/character surfaces need depth, moving light, clear materials and restrained living motion | **Mochi product launch**, [P244](../../taketwo-filmera-references/references/prompts/fm-2d8911d635ab7cf0.md); [inputs](../../taketwo-filmera-references/references/templates/mochi-product-launch.md) | Macro rim light, transmitted light, contact shadows, off-axis diffusion and controlled exposure preserve form. Its living stillness is useful for a quiet commercial, not evidence of matching a dense explainer. For exaggerated glossy food and flashing glasses, see Grandma P038 shots 8 and 14. |
| Flat motion graphics need event-driven transformations, overshoot, highlights and sound cues | **Vector product ad**, [Abdul's timed prompt](../../taketwo-abdul-shakoor-references/references/threads/2092968802283852088.md) | Launch → impact → opening → fizz → reveal connects movement to events; flat highlights differ from dimensional reflections. Reconcile its contradictory palette and impossible flash timings. Constant flashes and loud effects are source choices, not defaults; this does not substitute for spatial camera travel. |
| A speaker needs an attached voice reference and timed body emphasis | **Ace vs Natsu**, [P214](../../taketwo-filmera-references/references/prompts/fm-f502c799bf0f8e35.md) and [take record](../../taketwo-filmera-references/references/templates/ace-vs-natsu-two-fire-users-collide.md); then [Voice](../../taketwo-voice/SKILL.md) | The host is bound to `Audio1`; microphone, lean and fist emphasis align with dialogue. The example is Chinese sports-announcer delivery, not a universal voice style or a promise of exact audio preservation. Bind your actual speaker/audio using the current provider. |

For a simple photographic UGC take, start with
[Production](../../taketwo-production/SKILL.md) and the relevant
[Abdul solo-performance case](../../taketwo-abdul-shakoor-references/SKILL.md).
For a caption-only change to accepted footage, use
[Editing](../../taketwo-editing/SKILL.md); no new generation example is needed.
Other problems can use the [Filmera catalog](../../taketwo-filmera-references/references/INDEX.md)
or [Abdul catalog](../../taketwo-abdul-shakoor-references/references/INDEX.md).
If neither has a suitable case, mark the approach as new and test it rather than
claiming that an unrelated example validates it.

## Make the reference change the request

Record a compact explanation in the existing shot notes: **what was read → the
specific mechanism retained → its implementation → the observable result to check**.
Include what you intentionally leave behind when the source differs. No separate
form is needed. These are worked adaptations, not tested production outputs:

**Expressive animated explainer.** From Grandma P038, borrow cause-and-reaction,
body acting and prop state. A fee stack grows: the character tries to steady it,
knees bend under the load, a sleeve catches a falling page, then the character
notices the highlighted fee and straightens. Keep that page in the same hand into
the next shot. Direct anticipation, action and settle within the spoken beat. Do
not copy the granny's permanent design, 18-shot structure or cooking story. Review
the full movement and handoff; blinking on a still torso does not satisfy it.

**Camera descent between two ideas.** From the drawn-route method and physical
handoff example, borrow route clarity and continuity. Plan the outgoing and
incoming views together: camera above the chamber, drops past a foreground rail,
passes an occluding surface, arrives beside the gavel. Specify viewing direction,
relative foreground/background movement, speed change and the reveal. A clean
scene reference plus an explicitly labelled camera guide can clarify the route
if the provider accepts that input mode. A layered or 3D local construction is
also valid if its visible behavior matches. Do not pair a slow chamber push with
a locked gavel image and call a downward blur the same move. Check the result on
either side of the occlusion and after trimming; the arrow and prompt alone do
not prove travel. This adapts methods, not a library example of this exact shot.

**Fine finish.** If the reference shows a glint moving over a curved object, plan
which surface catches light, how the highlight travels and how briefly it peaks.
Mochi's material/light separation and Grandma's glossy food are useful starting
points, not permission to add full-frame flashes. Inspect full-size before/peak/
after frames alongside the source. Preserve a deliberate reading hold instead of
chasing a universal "zero stills" target.

The selected examples inform a request. Only an inspected representative output
can establish that the uncertain technique works for this brief; test that before
expanding dependent paid shots. A successful probe should become usable footage,
not another discarded full draft.
