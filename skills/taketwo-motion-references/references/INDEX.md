# Motion and cinematography catalog

Motion Prompt and Melies captured 2026-10-15; Everest Chris references added
2026-10-19. This collection contains 120 local English Motion Prompt entries with
source prompts/code, 424 Melies technique summaries, and all 69 Everest Chris
component families with 207 variants and five deeper notes. Counts are source
entries, not distinct techniques across collections. Each source retains its own
attribution.

## Motion Prompt

Shohei Ohtaki's MIT-licensed examples, pinned to commit
[`770eefb7091c`](https://github.com/showheyohtaki/motion-prompt/tree/770eefb7091cc725ab0eb6d4ef5cbf28b28e282c).
Each category has 24 entries. The indexes link short asks to full English prompts,
element implementations, shared kits and live demonstrations.

| Category | IDs | Useful for |
|---|---|---|
| [Motion graphics](motion-prompt/motion.md) | 001–024 | Entrances, text, easing, masks and graphic transformations |
| [Camera and transitions](motion-prompt/camera.md) | 025–048 | Viewpoint, focus, time and edit mechanics |
| [UI](motion-prompt/ui.md) | 049–072 | Component behavior in an interface demonstration |
| [Web effects](motion-prompt/lp.md) | 073–096 | Scroll, hover and page effects when the brief needs them |
| [Photography](motion-prompt/photo.md) | 097–120 | Lighting, optics and finish |

The [English catalog](motion-prompt/catalog.json) contains meaning, short ask,
summary, specifications and tags for every entry. Full prompt files and code are
unmodified upstream English files; occasional Japanese labels/code comments remain
inside those originals. The Japanese edition is not bundled. Keep the
[license](motion-prompt/LICENSE) and [third-party notices](motion-prompt/THIRD-PARTY-NOTICES.md)
with copied material. External social posts mentioned upstream are not included.

## Everest Chris

[Full catalogue: 69 families / 207 variants](everest-chris-catalogue.md), grouped by
purpose, with a short use case and every variant linked. The
[machine-readable catalogue](everest-chris-catalogue.json) also records source code
and project URLs. All 207 public variant pages were fetched and their titles and
download links checked; this does not establish their visual quality.

[Five deeper code-inspection notes](everest-chris.md) cover document excerpts,
screen zooms, before/after transformations, name lower thirds and framed B-roll,
plus shared adaptation guidance. They do not limit selection. Source code, project
dependencies and media are loaded from the source only when needed. Demos and
Taketwo adaptations have not been playback-tested, rendered or compared here.

## Melies

Browser-harness opened all 424 public technique pages and read their eight text
sections: narrative function, mechanics, use cases, comparisons, film examples,
prompting, common mistakes and questions. Each local entry condenses the useful
direction into three fields in new wording:

- **When to use:** the purpose and situation that make the technique useful.
- **How to direct it:** the mechanics to communicate in a shot request or edit.
- **What to check:** likely mistakes and distinctions from neighboring techniques.

Use these local notes to choose before opening the source. They are concise
Taketwo summaries, not a full rewritten mirror. Original prompts, complete film
examples and FAQs remain on the linked page; media and film claims were not
independently verified. Source: [Melies index](https://melies.co/cinematic-techniques).

Read a selected URL with `curl --fail --location --silent --show-error --max-time 30 URL`,
then extract its readable HTML text. On 2026-10-15, a direct fetch of
[Dolly Zoom](https://melies.co/cinematic-techniques/camera-movement/dolly-zoom)
included the prompt template, scene example and failure guidance outside script
tags. This verifies that page, not every link. If another page returns a shell or
requires interaction, use browser-harness. Inspect video separately when its
visible behavior matters.

| Category | Summarized entries |
|---|---:|
| [Camera Movement](melies/camera-movement.md) | 86 |
| [Framing and Shot Size](melies/framing.md) | 25 |
| [Camera Angles](melies/camera-angles.md) | 19 |
| [Lighting](melies/lighting.md) | 41 |
| [Composition](melies/composition.md) | 32 |
| [Lenses and Optics](melies/lenses.md) | 17 |
| [Color and Film Look](melies/color.md) | 19 |
| [Time and Motion](melies/time-and-motion.md) | 21 |
| [In-Camera and Optical Effects](melies/effects.md) | 57 |
| [Editing and Transitions](melies/editing.md) | 23 |
| [Atmosphere and Weather](melies/atmosphere.md) | 13 |
| [Genre Looks](melies/genre-looks.md) | 27 |
| [Viral Looks](melies/viral-looks.md) | 44 |

Machine-readable names, categories, summaries, links and page-review provenance:
[catalog](melies/catalog.json). All 424 entries have all three summary fields.
Named presets and familiar film terms can sit beside each other; the notes describe
the source's actual mechanism rather than inferring it from the name alone.

## Applying a selection

[Technique notes](technique-notes.md) distinguish camera travel, lens changes,
graphic motion and editing, with original Taketwo examples and observed source
limits. For scene-level direction, return to the
[shared example guide](../../taketwo-reference-analysis/references/directing-examples.md).
The [manifest](manifest.json) records exact capture scope and source-file hashes.
