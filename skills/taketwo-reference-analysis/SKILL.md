---
name: taketwo-reference-analysis
description: Decode a supplied ad's creative techniques, find relevant directing examples, and carry them into production and output comparison. Use for close cloning, reference matching or diagnosing missed motion, acting, staging and finish.
---

# Reconstruct how the reference works

Paths such as `scripts/taketwo` and `helpers/` are relative to the Taketwo folder:
`${CLAUDE_PLUGIN_ROOT}` when Taketwo is installed as a plugin, otherwise two folders above
this skill. Read Taketwo's main `SKILL.md` there first if it is not already loaded.

Obtain the actual reference video. Use browser-harness for pages requiring a real
browser, a configured YouTube MCP for discovery/metadata, and `helpers/fetch.py`
for selected downloads. A thumbnail and transcript cannot describe the performance.

For a clone, the reference sets the creative target as well as the subject and look.
Inspect the whole sequence before committing to the treatment or coverage. Start
with playback when available and timestamped overview frames, then inspect the
opening, transitions, reveals and small defining effects at native frame cadence.
Include the anticipation, action and settle on either side of each event. Open
full-size frames for material, lighting and facial detail; tiny contact sheets hide
these. If the user asks for every frame, inspect the complete sequence. Record the
actual sampling and listening limits; a 1 fps overview is not a motion review.

Use [creative grammar](references/creative-grammar.md) for a close clone or a
mismatch in craft. It explains what to inspect, with worked examples. Identify the
few mechanisms that make THIS reference recognizable, including subtle ones; do
not substitute a generic style label, a template or a previous ad's effects.

Before translating a clone's defining mechanisms into shot prompts, consult the
[technique-to-example guide](references/directing-examples.md). Search by the
production problem, not just the source's subject: an animated financial explainer
can need the grandma-and-chef acting example, a travelling viewpoint example and
neither example's story. Read the specific prompt and needed inputs, then record
the concrete adaptation in the sequence map below. Use a small relevant selection;
loading both archives or listing their names is not evidence of applying them.
An already demonstrated method can be reused without another library search.

For intercut interviews or scenes, first reconstruct the separate conversations.
In the project notes, associate each shot with its participants and physical setup;
adjacent question/answer shots may come from different interviews. Track where each
person sits or stands, whom they address, camera side, gaze height and microphone
reach within each setup. Mark uncertain relationships instead of inventing them.
Carry those setup identities into the generation plan, then reproduce the editorial
intercut. A list of timestamps and individual poses alone does not capture this.

Look for changes and relationships:

- Framing, camera height/distance, perspective, camera movement and capture clarity.
- Eyes and gaze targets; expression onset, peak and release; head angle and jaw.
- Torso, shoulders, breathing, weight, hands and contact with props or furniture.
- Spoken wording, word stress, pitch movement, intensity, speed, pauses and breaths.
- Who reacts to whom, interruption/turn-taking, distance and camera-side continuity.
- Visual metaphors, exaggeration, contrast, reveals, callbacks and the final payoff.
- Object and camera motion, layered timing, handoffs, depth, highlights and texture.
- Cuts, relevant B-roll, typography, hierarchy, sound events and deliberate holds.

Keep a compact sequence map in the existing project notes. For each defining
mechanism, connect **source interval and observed behavior → its storytelling job
→ adaptation for this brief → asset/request/edit that implements it → visible or
audible check**. Mark inference and uncertainty. A row saying "dynamic transitions"
is unfinished: describe what moves, what remains recognizable, and how it lands.
Separate identity from performance and adapt claims to current evidence; preserve
the source's deliberate creative choices unless the user changes that target.

Carry observations into the correct stage. The still establishes framing, body
visibility, identity and light. Video direction establishes the changing performance.
Voice direction carries stress and pace. The edit carries inserts, captions and cuts.
Ensure the chosen provider actually accepts each intended reference role.

Check the authored requests against that map before submitting them. For every
explicitly requested or defining feature, locate the actual prompt passage,
attached input or planned edit that creates it. If the plan promises a travelling
camera but the requests say locked off, or the plan promises expressive animation
but directs only lip movement, repair the implementation. Naming the technique in
the analysis does not carry it into generation. If it belongs in post, preview the
actual construction; "add it in editing" is not an implementation.

Before a paid batch, compare the style frame beside the corresponding reference
frame, and check prompt constraints against the observed features. "Painterly" does
not mean matte or depthless; don't forbid shine when the source uses it. Check the
planned animation coverage across the full script, especially if it is longer than
the reference. A budget-limited approximation must be identified before committing
to it, with the actual quality tradeoff; existing authorization remains valid.

Test the uncertain defining mechanism in a short representative sequence, including
its entry and exit. Use local previews or existing assets when sufficient; retain a
successful generated test in the final edit. Compare matching narrative beats with
the source, even when their timestamps differ. Record each defining feature as
matched, deliberately adapted, missing or unverified, with evidence from the output.
Fix the material mismatch before expanding. A correct prompt, readable captions or
clean render cannot certify the motion, staging or finish. Added grain cannot repair
faulty movement; constant zoom cannot replace meaningful visual events.
Finally compare source and candidate afresh for important differences the plan
never named; checking only your own checklist can preserve the original blind spot.

For examples outside the guide, browse [Abdul](../taketwo-abdul-shakoor-references/SKILL.md)
or [Filmera](../taketwo-filmera-references/SKILL.md). Their aesthetics do not
replace the supplied reference's choices.
