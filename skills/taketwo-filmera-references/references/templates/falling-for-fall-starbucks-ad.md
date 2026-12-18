# Falling for Fall - Starbucks Ad

Source: https://www.filmera.ai/templates/f62048b2-4da6-4ae7-9573-e502f24d8593

Captured 2026-10-16. External example; not a Taketwo-validated recipe.
Inputs, outputs and saved take details: [falling-for-fall-starbucks-ad.json](falling-for-fall-starbucks-ad.json).

## Why open this example

Use [P289](../prompts/fm-1de5439be1891346.md) for bullet time with an active
camera: an interrupted action establishes the products' positions; actors and
traffic freeze while the camera visits three floating products, then ordinary
time resumes and the original action concludes. Each product has its own surface
details, close-up and temporary title. This combines camera travel with a reading
hold, rather than freezing the entire frame.

P285–P287 separate the character's face reference from body/outfit references;
P288 covers multiple views of the same sidewalk; P291–P293 supply the products.
[P290](../prompts/fm-d9af683737338988.md) proposes a separate music cue that
changes texture during the freeze. Its node has no saved take, so no generated
music or finished mix is established by that prompt.

Source limits: current NORA node text describes a leather jacket/boots while later
sheet variants and video direction specify a tank top/shorts/sandals. Use the sheet
actually attached to the video. The timeline ends at 12s, but the video take settings
and duration metadata say 15s. The music scratch is at 2s while the video freezes at
3s. Reconcile those events to the actual edit rather than copying every timestamp.
Generated product titles and the source's Filmera end-panel are creative content,
not reliable exact typography or a required CTA. Only text/metadata were reviewed;
the saved output's freeze, camera path, lettering and mix remain unverified.

## Source records

- **P285, character-sheet:** [fm-1215b781f423b02d](../prompts/fm-1215b781f423b02d.md) — 01 · NORA
  Source paths: `/nodes/5/data/prompt`, `/nodes/5/takes/0/snapshot/prompt`
- **P286, character-sheet:** [fm-8ff17a65c108c9cc](../prompts/fm-8ff17a65c108c9cc.md) — 01 · NORA
  Source paths: `/nodes/5/takes/1/snapshot/prompt`
- **P287, character-sheet:** [fm-5749c641bcf851bc](../prompts/fm-5749c641bcf851bc.md) — 01 · NORA
  Source paths: `/nodes/5/takes/2/snapshot/prompt`
- **P288, location:** [fm-616a49dc5af37d22](../prompts/fm-616a49dc5af37d22.md) — 02 · MANHATTAN
  Source paths: `/nodes/6/data/prompt`, `/nodes/6/takes/0/snapshot/prompt`
- **P289, video-direction:** [fm-1de5439be1891346](../prompts/fm-1de5439be1891346.md) — GEN 1 · Falling for Fall · 12s
  Source paths: `/nodes/7/data/prompt`, `/nodes/7/takes/0/snapshot/prompt`, `/nodes/7/takes/1/snapshot/prompt`, `/nodes/7/takes/2/snapshot/prompt`, `/nodes/7/shots/0/prompt`, `/theater/view/shots/0/prompt`, `/nodes/7/takes/0/snapshot/promptTemplate`, `/nodes/7/takes/1/snapshot/promptTemplate`, `/nodes/7/takes/2/snapshot/promptTemplate`
- **P290, audio:** [fm-d9af683737338988](../prompts/fm-d9af683737338988.md) — MUSIC 01 · Fall Groove · 12s
  Source paths: `/nodes/8/data/prompt`
- **P291, prop-product:** [fm-b9e7dad9e2e8e7d3](../prompts/fm-b9e7dad9e2e8e7d3.md) — 03 · MUFFIN
  Source paths: `/nodes/9/data/prompt`, `/nodes/9/takes/0/snapshot/prompt`
- **P292, prop-product:** [fm-31996eb4c3f8cd38](../prompts/fm-31996eb4c3f8cd38.md) — 04 · COLDBREW
  Source paths: `/nodes/10/data/prompt`, `/nodes/10/takes/0/snapshot/prompt`
- **P293, prop-product:** [fm-1ae0c3a6ebbb73d7](../prompts/fm-1ae0c3a6ebbb73d7.md) — 05 · LOAF
  Source paths: `/nodes/11/data/prompt`, `/nodes/11/takes/0/snapshot/prompt`
