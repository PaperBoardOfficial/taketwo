---
name: taketwo-production
description: Direct live action and character animation with suitable reference assets, shared staging, whole-body performance and physical camera motion. Use when sourcing or generating footage, including presenters and multi-person scenes.
---

# Establish the shot, then direct change

Paths such as `scripts/taketwo` and `helpers/` are relative to the Taketwo folder:
`${CLAUDE_PLUGIN_ROOT}` when Taketwo is installed as a plugin, otherwise two folders above
this skill. Read Taketwo's main `SKILL.md` there first if it is not already loaded.

Read the current reference analysis and unresolved feedback before designing new
shots. For a close clone, new mechanism or previously failed mechanism, use the
[technique-to-example guide](../taketwo-reference-analysis/references/directing-examples.md)
to find an applicable original prompt, then adapt its input roles and direction.
The chosen method must appear in the actual request or edit construction, not only
the project plan. Read the casting section below for photographic people; animated
characters follow their own inspected style references.

For any new or changed speech, read [Voice](../taketwo-voice/SKILL.md) before
submitting. Establish a heard performance and one inspected speaking pilot before
batching. Audio-first and native-speech pilots are both valid; a still, voice ID
or transcript cannot verify delivery. Use `--speech pilot` for a native audition
and `--speech reviewed --performance RECORD` for production backed by listening
evidence. Non-speaking footage uses `--speech none`. Check that the record applies
to the current character, script and direction; the helper cannot judge that fit.

For realistic human presenters, start from a suitable supplied real photo, an
accepted photo-grounded character, or source real-photo candidates before creating
the still. Text-only casting is a fallback when those references are unavailable
or the brief deliberately calls for a different approach. The user's successful
route starts from a real photo and edits selected features, hair, wardrobe or setting.
Attach the actual image to an image-edit model; describing it in text is insufficient.

### Find and inspect photographic references

Keep [ScrapeCreators MCP Pinterest search](../../tools.md#pinterest-person-references)
as the person-photo search route. Follow its prepare/call/import workflow: reserve
the search budget, call the agent's connected MCP tool once, then import its result.
Reuse completed receipts and recover uncertain calls before another paid search.
Download candidates and labelled contact sheets; search results are not approved
references. Complete the visual review below before
using a sourced person in an image-edit or video request.

Build a short query from the **person, actual situation and capture style** needed
by the brief. Search as someone describing a photograph or recording, rather than
writing an image-generation prompt. Adapt these starting points:

| Needed reference | Query to try |
|---|---|
| Casual car presenter | `woman car selfie daylight` |
| Person speaking in a kitchen | `man cooking at home kitchen vlog` |
| Broadcast presenter with desk and hands | `female news anchor desk behind the scenes` |
| Shared street-interview staging | `street interview two people microphone` |
| Shared podcast staging | `podcast host guest recording studio behind the scenes` |

Add relevant age range, framing or setting when the results need it. Avoid leading
with generic generation adjectives such as `perfect`, `hyperrealistic` or `8k`, or
searching for `AI avatar` when sourcing photographs. `UGC creator` may help find a
creator, but it can also surface avatar promotions; it is not an authenticity cue.
No query guarantees real people. If results miss the scene, hide faces or look
synthetic, change the query based on that failure instead of accepting the least-bad
image. For example, kitchen selfies dominated by mirrors call for cooking/vlog
context; glossy anchor portraits call for studio or behind-the-scenes context.

Inspect the contact sheet, then **open each shortlisted individual image at its
available resolution**. Check photographic skin texture, hairlines and loose hairs,
eyes/teeth, ears/jewelry, visible hands, clothing edges, shadows and background
geometry. Reject visible generation artifacts, waxy or heavily filtered faces and
references too small or obscured for the shot. Symmetry, attractiveness or smooth
skin alone cannot establish whether an image is synthetic. Also assess the actual
framing, gaze and body visibility needed; a convincing face in the wrong pose is
not automatically a useful reference.

Read the pin's description and follow its source link when available for context.
An AI disclosure disqualifies it as a real-photo reference; an original photo post,
newsroom page or coherent set of related photos provides stronger evidence than
an unattributed repost. If source context is unavailable, record that uncertainty
and seek a better-supported candidate when authenticity matters. Do not turn a
visual impression into a verified identity or assume a public pin grants endorsement
rights.

In the existing `project.md`, record the selected file, query, pin/source URL, what
you actually inspected, why it fits and any source uncertainty. A download or contact
sheet is not a review. If none passes, refine the search within the current budget;
do not silently substitute text-only casting. For a new character, edit selected
features while retaining photographic texture and coherent anatomy; don't beautify
everything. Inspect the edited result again before generating video.

### Direct the performance

Use inspected references to establish identity, composition, wardrobe and light.
Inspect the resulting face and body at the intended
framing. Natural asymmetry and skin detail can help; a convincing still does not
prove a convincing performance. Match the desired capture quality and preserve
fine detail when resizing working images. For smaller images, downsample cleanly
without a noise/compression pass; keep reference sheets intact rather than cropping
away their panels.

Use the image model's smallest supported output tier. If it starts at 1K, that is
a temporary provider intermediate: save the working image within 720x1280
(1280x720 landscape) before feeding it to video generation or editing. A 9:16
image becomes 720x1280; other reference shapes keep their proportions, with no
cropping or upscaling. The [provider helper](../../tools.md#provider-inputs-and-recovery)
does this for image output paths and records both sizes. Do not request 2K/4K.
Generated video remains capped at 720p.
Describe skin as it is in the source; realism words for features the person lacks,
such as freckles, get invented. Check the provider's current image models before a
face restore ([presenter image notes](references/presenter-images.md)).

Choose assets according to the shot: an existing full frame may already contain
person, location and props. New angles, multiple people or handled products may
need separate identity, location, prop or wardrobe views. A storyboard helps when
the sequence benefits from visual planning. Keep each reference's role explicit;
a sheet collage is not automatically a start frame.

For reference matching, use the [reference analysis](../taketwo-reference-analysis/SKILL.md)
to choose and verify the treatment. Compare representative style frames with their
source frames before propagating the look. Prove uncertain motion or a scene handoff
in a short sequence before batching related shots; inspecting isolated attractive
stills cannot verify a transition, animation density or performance.

When spatial camera travel defines the reference, plan its route before creating
isolated start frames: starting viewpoint, foreground passed, subject action,
speed changes and landing view. Open
[drawn motion paths](../taketwo-filmera-references/references/drawn-motion-paths.md)
when a guide could clarify that route. An annotation is a directing aid, not proof
of motion; a supported reference mode and an inspected take are still needed.
Distinguish camera movement from subject movement. Keep guide markings out of the
scene, and do not combine reference attachments with incompatible first/last-frame
fields. Choose shot lengths from the reference's rhythm and feasible action,
rather than making every shot a long take or a generic slow push-in.

For each distinct conversation, establish its own shared staging arrangement with
positions, seated/standing heights, distance, gaze targets, microphone/hand assignments
and camera side. Derive coverage from that arrangement, using a shared reference
frame when separate portraits leave the geometry ambiguous. An intercut ad may
alternate a seated interview and a standing interview; keep each setup consistent
when returning to it. Check paired speaker/listener shots together for compatible
gaze directions, heights and microphone reach against the declared shared setup
before expanding production. Inspect the actual eyes and head angle through the
exchange; the prompt saying "level eye height" or a microphone entering from the
correct side does not verify vertical gaze. For partners seated at similar eye
heights, their conversational gaze should travel across toward each other; separate
a brief thinking glance from sustained attention above the partner. Let the
listener react to the speaker. Preserve important state within the conversation:
the same object, held in the same hand, with the prior action's consequences present.

Direct performance as changes in intention and visible behavior. Connect face,
head, breath, posture, shoulders and gestures to the line. Specify an expression's
change and release where useful. Do not impose permanent squinting, raised eyebrows,
laughter or frozen posture. Voice stress and visual emphasis should belong to the
same beat. Use time windows for events that need coordination, and check their
feasibility together with the dialogue.
Surprise, disbelief and shock overshoot in generated video: the eyes pop with white
around the iris and the double-take turns cartoonish, which reads as synthetic. For a
realistic person, carry the reaction in small behavior (a brow lift, eyes widening a
touch and relaxing, a breath out, a late half-smile), say the eyes keep their normal
size, and do not write "eyes wide" or copy such an expression-sheet label. "Real
disbelief" and "eyes wide, mouth open" gave a car-prank stranger popping eyes in
Seedance 2.5; the retake directed this way held normal eyes. Inspect every reaction's
frames before accepting a take.
For a locked-off talking head, write eye contact and a fixed distance as constraints;
a directed glance became a held eye-roll and a lean-in refocused and softened the face
([observed](../taketwo-editing/references/timing-and-motion.md#talking-head-gaze-and-distance)).
Inspect physical actions at native frame rate. If a continuous fall looks floaty,
test a motivated cut from the tip-back to the splash instead of repeating the same
failed prompt; see the [observed action failure](../taketwo-editing/references/timing-and-motion.md#physical-action).

Attach selected audio with its speaker and role, and direct the whole body to the
same performance. Inspect the generated result; a reference is not an exact-audio
guarantee. Speech-to-speech can change voice identity without fixing flat delivery.

For stylized character animation, the guide's Grandma-and-chef route covers acting
and rhythm; the pizza-delivery route covers action-driven camera coverage. Choose
for the current problem, then write the current shot's request rather than merging
entire prompts. Translate tags to actual provider attachments and reconcile
sheet/board/request contradictions. Source examples can themselves contain errors.

Use current provider documentation or exposed schemas for model IDs, supported
inputs, duration, resolution and cost. The user's model choice controls; v2 has no
Kling-version fallback or automatic substitution. Kie and Higgsfield support
generation through [provider.py](../../helpers/provider.py); the actual request
selects the image/video/lip-sync operation. Discovery does not authorize spending.
The user's current preference (2026-10-12) excludes Google generation models such
as Veo and nano-banana. Honor that until changed; it does not exclude Google search
for real reference material. Resolve the requested model's current provider ID
rather than inheriting a previous project's model or a stale memory alias.

Record existing authorization in the project's budget. Save the exact request,
input roles, estimate and receipt. Submit once, then poll its ID. An unknown result
is a recovery problem, not an automatic retry. Inspect a short uncertain interaction
before expanding the production. Use [Voice](../taketwo-voice/SKILL.md) when
an accepted performance needs a voice variant or small pronunciation fix.
