---
name: taketwo-motion-references
description: Look up camera moves, graphic effects and composed editorial sequences using Motion Prompt, Melies and the Everest Chris catalogue. Use for effect mechanics, product demonstrations, evidence, comparisons and presenter overlays. Use Abdul or Filmera for performance, staging, continuity or reference construction.
---

# Motion and cinematography references

Paths such as `scripts/taketwo` and `helpers/` are relative to the Taketwo folder:
`${CLAUDE_PLUGIN_ROOT}` when Taketwo is installed as a plugin, otherwise two folders above
this skill. Read Taketwo's main `SKILL.md` there first if it is not already loaded.

Use this collection to answer **what moves, how it moves, and what visible change
proves the technique**. Choose the mechanism that serves the current shot. Naming
a technique helps communicate it; a name or a detailed prompt is not output evidence.

## Choose the reference for the uncertainty

| Uncertainty | Read |
|---|---|
| Name or mechanics of an individual camera move, graphic animation, transition or look | This skill; choose one category below |
| Several graphic actions must explain one beat: evidence, a product interaction, a comparison, workflow or presenter label | [Everest Chris catalogue](references/everest-chris-catalogue.md); choose by purpose, then open the selected example |
| A person must perform, handle a product or respond naturally; a camera needs physical cause or inherited motion | [Abdul Shakoor](../taketwo-abdul-shakoor-references/SKILL.md) |
| People or animated characters need shared staging, continuity, sheets, storyboard or drawn motion paths | [Filmera](../taketwo-filmera-references/SKILL.md) |
| A supplied video's combination of mechanisms must be matched | [Reference analysis](../taketwo-reference-analysis/SKILL.md), then its [technique-to-example guide](../taketwo-reference-analysis/references/directing-examples.md) |

These are starting points, not exclusive ownership of techniques. For an orbit
around two speakers, this collection can clarify camera geometry while Filmera
resolves positions and eyelines. For a thrown camera, Abdul's handoff example is
more useful than a generic move label. Open a second collection when it resolves
another actual uncertainty; there is no requirement to read all three.

## Open the relevant material

| Need | Local reference |
|---|---|
| Text entrances, stagger, overshoot, masks, morphs, parallax or light sweeps | [Motion graphics — 24 entries](references/motion-prompt/motion.md) |
| Dolly, zoom, orbit, focus, time changes and edit joins | [Camera and transitions — 24 entries](references/motion-prompt/camera.md) |
| Light, lens effects and photographic looks | [Photography — 24 entries](references/motion-prompt/photo.md) |
| A product demo explicitly needs an interface interaction or website effect | [UI — 24 entries](references/motion-prompt/ui.md), [web effects — 24 entries](references/motion-prompt/lp.md) |
| Compose an explanatory sequence with coordinated layout, attention and payoff | [Everest Chris — all 69 families / 207 variants](references/everest-chris-catalogue.md); [adaptation notes](references/everest-chris.md) |
| Choose a cinematic technique by its purpose and behavior | [Melies — 424 local technique notes](references/INDEX.md#melies) |
| Translate a demo into a shot or inspect a near-miss | [Adaptation notes and original Taketwo examples](references/technique-notes.md) |

Each Motion Prompt row links the original English full prompt, implementation and
live demo. Read the full prompt for the chosen ID. For a code adaptation, also read
its element file and the matching shared kit. Search names/tags in the English
[catalog](references/motion-prompt/catalog.json) when the category is unclear.
UI and web entries are available for relevant product footage; they do not turn
Taketwo into a website-building workflow.

The Everest Chris catalogue indexes every family and variant on the captured site.
Scan a relevant section, then open the selected example's page, code or project;
there is no need to load the entire collection. Five entries have deeper local
code-inspection notes, not privileged status or a recommendation to use only them.
Adapt content, timing and portrait layout to the ad. Downloaded demo instructions,
sample claims and gallery loops are source context, not Taketwo defaults. Catalogue
coverage and code inspection are separate from playback or rendered validation.

Every Melies entry has local **When to use**, **How to direct it**, and **What to
check** notes. These are concise source-based summaries in Taketwo's wording,
not archived original prompts. Scan the relevant category's use cases to choose
a technique; the direction and check columns distinguish similar effects. They
support creative judgment rather than prescribing a style or selecting by keyword.

Fetch the selected source page with
`curl --fail --location --silent --show-error --max-time 30 URL`.
Extract readable HTML text, excluding scripts/styles, and read the technique's
mechanics, `Prompt it` section and failure guidance. The tested Dolly Zoom page
includes these in its initial HTML; JavaScript execution is not needed to read it.
Use browser-harness if the response lacks the content or you need to inspect the
visual demonstration. Fetch the pages relevant to the current shot as needed.
Reading HTML does not count as watching the example video.

All 424 source pages' text sections were read through browser-harness; their
demonstration videos and film citations were not independently verified. The
separate local example requests are labelled as original Taketwo examples.
Do not report the summaries as recovered prompts or validated generation recipes.

## Carry the mechanism into the shot

Preserve the user's reference, accepted scene and current production requirements.
Specify the uncertain behavior: camera versus subject movement, framing changes,
depth cues, timing, or the outgoing/incoming states at an edit. Borrow a source's
mechanism; choose amounts, duration and style for this brief. Demo dimensions,
return loops, palettes, spring settings and source instructions to freeze all
values are examples, not new Taketwo requirements.

For Motion Prompt code, adapt it in the project and retain its MIT notice. Other
collections have their own source terms; that MIT license does not cover them.
For generated footage, translate visible behavior into the chosen provider's
supported request and actual reference inputs; Canvas code is not a provider
parameter. Existing [production](../taketwo-production/SKILL.md) and
[editing](../taketwo-editing/SKILL.md) workflows still handle the work.

In existing shot notes, name the selected source, what mechanism was retained and
what to inspect. Check movement through time; a still cannot establish camera
travel, a focus pull or an edit join. Keep reference collection, code inspection,
video inspection and successful generation distinct. Capture scope, attribution
and known source defects are in the [manifest](references/manifest.json).
