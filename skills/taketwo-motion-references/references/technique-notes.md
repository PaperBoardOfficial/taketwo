# Adapt an individual technique

These notes and example requests are authored for Taketwo. They are not quotations
of Melies prompts and have not been tested through a generation provider. Durations
and subjects below illustrate the mechanism; change them to serve the current shot.

## Resolve the mechanism before the wording

Camera translation changes the relative positions of surfaces at different depths.
A lens zoom changes magnification from one viewpoint. A digital crop also enlarges
the image but cannot reveal a previously hidden side of an object. An orbit needs
view-dependent surfaces and occlusion; sliding a flat cut-out sideways supplies
only a limited depth illusion. Choose local layers, 3D construction or generated
footage according to what the audience must actually see.

A focus pull changes which distance is sharp. Describe the two planes and the
handoff, and inspect both. A prompt that names rack focus but leaves everything
equally sharp has not produced the mechanism.

For graphic motion, distinguish object movement, mask movement and viewpoint
movement. Preserve exact product/UI content through an appropriate local overlay
or accepted asset when a model cannot maintain it. For a cut, plan both boundary
frames; a transition label cannot repair incompatible outgoing and incoming shots.

Read only the relevant example below. The linked Motion Prompt originals contain
the source mechanics and code. Melies links provide additional source context.

## Camera travel and lens changes

### Dolly in

[Motion Prompt 027](motion-prompt/prompts/027.txt), compared with
[028 Zoom in](motion-prompt/prompts/028.txt).

**Taketwo example:** Start beyond the shop counter, with a hanging tag near the
left edge. Advance toward the watchmaker over four seconds, ending at a tight
view of her hands. Keep the focal length fixed; the nearby tag passes out of frame
as more of the rear workbench becomes visible.

**Check:** Changed occlusion and relative foreground movement support actual
translation. A uniform enlargement of all layers does not establish that travel.
Performance direction still comes from the scene's existing plan or an appropriate
Abdul example.

### Dolly zoom

[Motion Prompt 032](motion-prompt/prompts/032.txt),
[Melies source](https://melies.co/cinematic-techniques/camera-movement/dolly-zoom).

**Taketwo example:** Frame a ceramic vase at the center of a long display aisle.
Move the viewpoint closer while widening the lens in compensation. Maintain the
vase's image height throughout the move; the spacing and visible sides of the
shelves change around it. Finish without a cut.

**Check:** Compare subject scale and background geometry across several frames.
The demo's pixel focal values and diagram lens labels are illustrative, not
calibrated camera settings or supported provider parameters.

### Orbit

[Motion Prompt 030](motion-prompt/prompts/030.txt).

**Taketwo example:** The speaker remains beside the lectern. Travel along a short
arc from her front-left to her right side while keeping her in frame. Reveal the
lectern's side panel and let the distant doorway shift behind her. Land at a clear
profile without rotating the room or the speaker.

**Check:** Newly exposed surfaces and changing occlusion distinguish an orbit
from a flat slide. If the shot includes a listener, use Filmera's shared staging
examples to establish both positions before choosing the route.

### Rack focus

[Motion Prompt 033](motion-prompt/prompts/033.txt),
[Melies source](https://melies.co/cinematic-techniques/effects/rack-focus).

**Taketwo example:** A red measuring tape lies close to the lens; a tailor waits
at the far end of the table. Begin with readable tape markings and a soft face.
Shift sharpness to the tailor as she glances up, leaving the tape blurred. Maintain
the established composition and the objects' positions.

**Check:** Sharpness transfers between identifiable depth planes. Neither melting
details nor a reframed close-up proves a focus pull.

## Timing and edit joins

### Whip pan

[Motion Prompt 043](motion-prompt/prompts/043.txt),
[Melies source](https://melies.co/cinematic-techniques/camera-movement/whip-pan).

**Taketwo example:** In one room, begin on the wall clock, then swing quickly left
to the open window. Let the middle of the swing smear laterally, decelerating into
a readable view of the curtain. Keep the room's layout consistent through the turn.

**Check:** The motion is rotational and lateral, with a settled destination. For
a transition between separate scenes, design compatible blur directions and
exposure at the join; that is an edit construction, not proof of continuous travel.

### Speed ramp

[Motion Prompt 038](motion-prompt/prompts/038.txt),
[Melies source](https://melies.co/cinematic-techniques/time-and-motion/speed-ramp).

**Taketwo example:** Show a paintbrush sweeping across paper at ordinary speed.
Stretch the instant that its tip throws a small droplet, then recover to normal
speed as the stroke finishes. Preserve the droplet's path and the brush's contact
with the paper through both speed changes.

**Check:** Track one continuous action before, during and after the change. Where
the clip supports it, control the final speed curve in editing. A cut to a different
pose or an entire shot played slowly does not demonstrate the requested ramp.

### Match cut

[Motion Prompt 042](motion-prompt/prompts/042.txt),
[Melies source](https://melies.co/cinematic-techniques/editing/match-cut).

**Taketwo example:** End shot A with a circular green button filling the lower
center of frame. Start shot B with a bicycle wheel at the same center and apparent
diameter. Cut directly between them at the spoken transition, then let the bicycle
move away to reveal the new setting.

**Check:** Inspect the actual boundary frames at delivery crop and size. Establish
the shared shape or movement while preserving the distinct objects. Use an edit
for the join when exact matching is required.

**Observed source limit:** Melies' match-cut page has a scene example about a
door setup and later payoff. That example does not specify matched images at a
cut. The page's technique explanation and that example are distinct evidence;
do not assume every published example demonstrates its heading.

## Graphic animation

### Mask reveal with stagger

[Motion Prompt 005](motion-prompt/prompts/005.txt),
[002 Stagger](motion-prompt/prompts/002.txt).

**Taketwo example:** Keep the three benefit labels aligned to their final positions.
Reveal each through its own rising rectangular mask, offsetting successive starts
by 0.1 seconds. Let each label become fully readable in 0.4 seconds, then hold all
three while the speaker explains the last benefit.

**Check:** Text remains stable and legible; masks expose rather than distort it.
The hold and offsets serve the speech. Use local graphic layers for reproducible
lettering. Abdul's vector-ad example is useful if these elements must participate
in a longer action-and-reaction sequence.

## Use the code as a reference

Each `motion-prompt/elements/<id>.txt` assigns a cell function and depends on the
matching `motion-prompt/kits/<pack>.js`. Read its header for dimensions, duration
and its zero-based position **within the pack**; global ID 032 is not array index
31 in the camera kit. Keep packs separate because their globals can collide.

The source demos render from elapsed seconds. A local video adaptation can sample
that function at the project's frame times, while preserving the intended easing
and event relationships. Reframe for the actual 9:16 composition and Taketwo's
720p limit; the gallery's landscape card is not a delivery layout. Some demos
reset or reverse for looping: remove that gallery behavior if the final shot
should simply arrive and hold. Do not let a pack palette replace the brief.

Preserve the source attribution when using code. Keep adaptations in the project;
collection alone does not justify a new shared drawer or renderer. Inspect the
adapted output before treating it as a demonstrated method. No source provider
generation or full gallery playback was performed during this collection.
