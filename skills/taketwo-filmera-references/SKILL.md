---
name: taketwo-filmera-references
description: Adapt Filmera prompt-and-take workflows for shared staging, multi-character performance, stylized character animation, continuity, reference sheets, storyboards and drawn camera or subject paths. Use when generation needs a concrete scene-building, acting or motion-reference example.
---

# Filmera references

Paths such as `scripts/taketwo` and `helpers/` are relative to the Taketwo folder:
`${CLAUDE_PLUGIN_ROOT}` when Taketwo is installed as a plugin, otherwise two folders above
this skill. Read Taketwo's main `SKILL.md` there first if it is not already loaded.

Choose an example that resolves the current scene's uncertainty. Inspect its prompt
and actual input attachments; view its output when judging appearance or motion.
These are external examples, not Taketwo-validated recipes. Load only what helps
the current brief.

If you know the needed behavior but not the story's name, use the
[technique-to-example guide](../taketwo-reference-analysis/references/directing-examples.md).
It links the relevant original prompt directly and explains its limits. Match the
mechanism, not the characters or topic; borrowed direction must reach the actual
request and its output check.

## Useful reasoning

- Select assets for the planned shots. Identity, environment and prop references
  answer different questions; generate useful views rather than ornamental sheets.
- Establish a shared situation before its coverage: positions, distance, gaze
  targets, light, camera side and held objects. Two portraits alone do not establish
  a conversation. A composed first frame can make those relationships visible.
- Carry that situation through close-ups and reactions. Direct the listener as
  well as the speaker; connect expression, breath, posture and purposeful gestures.
- Let consequential state persist: a released object stays where it landed, a
  wet person stays wet, and the next shot starts from the prior action's result.
- Match rhythm to information and reaction. A reveal needs time to read; a
  purposeful hold can support an energetic sequence. Tie sound to relevant events.
- Use a storyboard when sequencing or composition benefits from one. Reconcile it
  with the selected request and attachments; the board's decorative style is not
  the production method.

## Open the relevant case

- Conversations and opposing eyelines: [I, Robot](references/templates/i-robot-ai-automation.md).
- Listening, expression and over-the-shoulder coverage: [Off Season](references/templates/off-season.md).
- Small body motion, contrasting voices and props: [Sitcom Dog](references/templates/sitcom-dog-martini.md).
- Multiple identities, location and product roles: [Garlic Chilli](references/templates/garlic-chilli-product-ad.md).
- Stylized 3D animation, Grandma/granny and chef: [Michelin Masterpiece](references/templates/michelin-masterpiece.md), especially [P038 shot direction](references/prompts/fm-aff863de0aacffad.md). Concrete whole-body acting, squash-and-stretch, smear frames, action-linked sound, prop continuity and changing pace with an intentional hold. Reconcile its storyboard and reference-number inconsistencies; do not copy its shot count or timing as a universal recipe.
- Action-driven tracking, whip pans, overhead routes and orbit coverage: [Pizza delivery P164](references/prompts/fm-168c7deab0b5f35b.md), with [its preceding video and saved takes](references/templates/piizza-delivery-animation.md). This continuation uses `video_1`; separate camera angles are not proof of seamless travel.
- Arrows drawn on an image to guide camera/subject motion: [Drawn motion paths](references/drawn-motion-paths.md), grounded in Dragon Ride · Golden Gate.
- One continuous route connecting exterior, interior and a reveal: [Mulberry Boys](references/templates/mulberry-boys-30s-one-take.md), especially [P284](references/prompts/fm-4a8cbdee37e1b3f3.md). Four identities, connected environment views and a returning car establish the route; this is prompt evidence, not a verified seamless output.
- Bullet-time product inspection: [Falling for Fall](references/templates/falling-for-fall-starbucks-ad.md), [P289](references/prompts/fm-1de5439be1891346.md). Separate frozen actors from moving camera and drifting products, then resume the interrupted action.
- Material transformation followed by an edited driving sequence: [Porsche Commercial](references/templates/porsche-commercial.md). Read the car's before/after states and the selected take; its 30-second directions also appear on a shorter take.
- Choreographed obstacles, camera-side continuity and dry-to-wet state: [Night Obstacle Run](references/templates/night-obstacle-run.md). The announcer and participant have different sound roles.
- A shared visual gag with persistent before/after states and timed reactions: [Static Shock](references/templates/static-shock-baby-and-bichon.md). Resolve the dog identity from the selected input, not the title or an older draft.
- Dimensional surfaces, controlled highlights, contact shadows and living stillness: [Mochi P244](references/prompts/fm-2d8911d635ab7cf0.md), with [input roles](references/templates/mochi-product-launch.md). Its quiet product rhythm should not replace a fast reference's motion.
- Short instructions applied to an existing performance: [Swap Multiple Actors](references/templates/swap-multiple-actors.md).
- An attached voice sample assigned to a speaker: [Ace vs Natsu, P214](references/templates/ace-vs-natsu-two-fire-users-collide.md). For creating the audio and passing it into new footage, use [Voice](../taketwo-voice/SKILL.md#generate-the-voice-before-the-video).

The linked JSON retains public take settings, input attachments and output URLs.
A prompt file can be shared by several templates or takes; its source paths are
listed in the template. Current node text and a saved take are distinct evidence;
choose the record belonging to the output rather than merging every draft.

Use [the catalog](references/INDEX.md) for other examples, [the strategy analysis](references/strategy.md)
for deeper reasoning, and [attribute questions](references/attributes.md) for
deliberate diagnosis. These questions are not compulsory fields.

Before adapting an example, check that its references are actually attached and
agree with its text. Known source defects include a fourth image mentioned but
absent from I, Robot's saved attachment list, and conflicting image numbers inside
Michelin, whose storyboard and video also disagree on shot count. Public settings
sometimes disagree with media duration. None of these
records is a ready-to-submit Taketwo request.

Borrow the useful mechanism, then write a coherent request for this brief and
provider. Sheet layouts, shaky cameras, film looks and long shot lists are specific
choices, not default requirements. Bracketed headings are prose organization;
reference tokens must map to the provider's real inputs. Preserve current operator
requirements: 9:16 video at maximum 720p, and working stills sized through the
[production workflow](../taketwo-production/SKILL.md), regardless of source settings.

These are external examples, not verified performance claims.
Capture scope: [manifest](references/manifest.json).
