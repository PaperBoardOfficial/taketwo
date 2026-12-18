---
name: taketwo-vox-style
description: Build Vox-inspired documentary explainers from still images and editing, using layered cut-out collage, paper reveals, parallax, charts, maps and word-timed motion. Use for this editorial treatment; no generated video is required.
---

# Turn still images into an explanation

Paths such as `scripts/taketwo` and `helpers/` are relative to the Taketwo folder:
`${CLAUDE_PLUGIN_ROOT}` when Taketwo is installed as a plugin, otherwise two folders above
this skill. Read Taketwo's main `SKILL.md` there first if it is not already loaded.

The useful grammar is **a visual argument unfolding in time**: isolate a subject,
show its relationship to a place, document or quantity, then transform the layout
as the explanation advances. Paper texture is a finish, not the mechanism.

This skill distills techniques studied from Vox-style documentary tutorials and
earlier explainer-ad experiments. It supports image-only production: stills,
masks, type, shapes and code supply the picture; narration and sound supply audio.
It does not require AI video, a new rendering backend, or the original assets.
The archival palette and timing examples are starting points for this treatment,
not rules for other Taketwo videos. Follow the current brief and delivery contract.

## Choose the relevant detail

| Problem | Read |
|---|---|
| Prepare photos, cut-outs, alpha, paper, typography and a coherent print finish | [Visual system](references/visual-system.md) |
| Build foreground occlusion, grounded parallax, portals, paper rolls, flying documents or whip handoffs | [Motion recipes](references/motion-recipes.md) |
| Explain a quantity, population, trend or geographic relationship | [Charts and maps](references/charts-and-maps.md) |
| Translate narration into frames, implement reproducible sequences and review the result | [Build and review](references/build-and-review.md) |

Read only what changes the current scene. For a close clone, also use
[reference analysis](../taketwo-reference-analysis/SKILL.md): the user's actual
video defines the target, including transitions and small material effects.

## Direct before decorating

1. Establish what the viewer should understand at the end of each spoken beat.
   Choose the visual relationship: comparison, scale, location, containment,
   cause, evidence or change. Keep the script coherent using
   [Writing](../taketwo-writing/SKILL.md); fewer explained points beat compressed
   legal or technical shorthand.
2. Decode the reference into layers **and events**. A useful scene note states:
   narration cue → image arrangement → movement/reveal → payoff frame → next
   handoff. Record what moves independently, what occludes what, camera anchor,
   easing, material highlights and the interval in the source. “Collage + zoom”
   does not capture a person rising behind a counter or a roll uncovering a page.
3. Make a compact asset sheet: source, purpose, transparency, shared crop/anchor
   and reusable layers. Separate exact copy and data from pictorial assets.
   Inspect a representative assembled frame at delivery size before multiplying
   assets. This is a local design check, not another user-approval requirement.
4. Bind motion to the accepted narration and measured word cues. Test the defining
   reveal or transition as a short usable sequence. Compare its incoming state,
   peak motion and readable landing with the reference, then reuse the mechanism.
5. Assemble the full argument, add restrained finish and sound, and inspect the
   actual export. Keep scene source, assets and timing together so a weak scene can
   be replaced without rebuilding unrelated work. Use existing render caching.

## What makes the treatment work

- Depth comes from occlusion, scale differences and contact shadows. A single
  flattened image cannot supply independent foreground/background movement.
- Motion has a destination: a document becomes readable, a person emerges, a bar
  reaches a sourced value, or a map arrives at a specific place. Preserve time to
  understand that destination; neither constant movement nor zero still frames is
  a quality target.
- Use matching masks and anchors for related layers. Wrong alpha, floating feet
  and a foreground sliding away from its background expose the construction.
- Render exact wording and numbers as type. Illustrative paperwork must not be
  mistaken for an authentic notice, screenshot or quotation.
- Keep real data legible and geometrically truthful. Texture may roughen a mark's
  edge; it must not change the relationship the chart communicates.
- This is dimensional collage, not articulated acting or a camera discovering
  unseen surfaces. If the reference requires those, a flat zoom is not a faithful
  substitute. Use [Production](../taketwo-production/SKILL.md) or an appropriate
  spatial construction when the user permits it; explain an image-only limit.

Use [Editing](../taketwo-editing/SKILL.md) for assembly, sound, variants and delivery.
Use the existing compositor or another appropriate installed renderer. The old
HyperFrames and Remotion projects explain construction; they are not a requirement
to install either, copy their dependencies, or replace Taketwo's tools.
