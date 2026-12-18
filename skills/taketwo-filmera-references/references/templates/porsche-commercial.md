# Porsche Commercial

Source: https://www.filmera.ai/templates/db417f45-de9a-47e1-b2fd-5c71a5dd2764

Captured 2026-10-16. External example; not a Taketwo-validated recipe.
Inputs, outputs and saved take details: [porsche-commercial.json](porsche-commercial.json).

## Why open this example

Start with [P296](../prompts/fm-a7ad34c223329966.md). The material transformation
has named physical stages: crawling liquid, grasping, dome, burst, exposed chassis
and body panels. The camera changes height as the object grows. Later shots become
edited inserts of the driver, controls and departure. A single moving build shot
and a beat-cut montage are different techniques within the same sequence.

[P294](../prompts/fm-668703d5a3d82542.md) includes both a wingless rear and a
rear with the wing deployed, plus cockpit and light details. Those views serve
later action and close-ups. [P299](../prompts/fm-d92e87e09c6bdb8b.md) proposes
music accents at specific moments; inspect the actual edit before placing them.

Source limits: the WOMAN image exists, but has no exposed image-generation prompt;
do not invent one or claim complete character-generation provenance. The selected
video is position 5 (T6), 24.75s in metadata, with 25s request settings and a prompt
still ending at 30s. P298 removes many interval labels but retains some absolute
times. P296/P297 are near-identical source variants, preserved for exact take
provenance, not separate techniques. The source also shows a running engine before
a later ignition action. These details require reconciliation. No saved video or
music was auditioned here, so this record does not establish physical accuracy,
transition quality or beat synchronization.

## Source records

- **P294, prop-product:** [fm-668703d5a3d82542](../prompts/fm-668703d5a3d82542.md) — 01 · GT3RS
  Source paths: `/nodes/5/data/prompt`, `/nodes/5/takes/0/snapshot/prompt`
- **P295, location:** [fm-6c62f50e447916c6](../prompts/fm-6c62f50e447916c6.md) — 02 · AVENUE
  Source paths: `/nodes/6/data/prompt`, `/nodes/6/takes/0/snapshot/prompt`
- **P296, video-direction:** [fm-a7ad34c223329966](../prompts/fm-a7ad34c223329966.md) — GEN 1 · Symbiote Build · 30s
  Source paths: `/nodes/7/data/prompt`, `/nodes/7/takes/1/snapshot/prompt`, `/nodes/7/takes/2/snapshot/prompt`, `/nodes/7/takes/4/snapshot/prompt`, `/nodes/7/takes/5/snapshot/prompt`, `/nodes/7/shots/0/prompt`, `/theater/view/shots/0/prompt`, `/nodes/7/takes/1/snapshot/promptTemplate`, `/nodes/7/takes/2/snapshot/promptTemplate`, `/nodes/7/takes/4/snapshot/promptTemplate`, `/nodes/7/takes/5/snapshot/promptTemplate`
- **P297, video-direction:** [fm-6024bd3aecb3c271](../prompts/fm-6024bd3aecb3c271.md) — GEN 1 · Symbiote Build · 30s
  Source paths: `/nodes/7/takes/0/snapshot/prompt`, `/nodes/7/takes/0/snapshot/promptTemplate`
- **P298, video-direction:** [fm-4a088cb772842413](../prompts/fm-4a088cb772842413.md) — GEN 1 · Symbiote Build · 30s
  Source paths: `/nodes/7/takes/3/snapshot/prompt`, `/nodes/7/takes/3/snapshot/promptTemplate`
- **P299, audio:** [fm-d92e87e09c6bdb8b](../prompts/fm-d92e87e09c6bdb8b.md) — MUSIC 01 · Symbiote Phonk · 30s
  Source paths: `/nodes/9/data/prompt`, `/nodes/9/takes/0/snapshot/prompt`
