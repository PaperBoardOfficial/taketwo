---
name: taketwo-abdul-shakoor-references
description: Adapt Abdul Shakoor's public prompt workflows for reference-grounded people, physical camera behavior, timed performance, animation and targeted video transformations. Use when a generation needs a concrete directing example.
---

# Abdul Shakoor references

Paths such as `scripts/taketwo` and `helpers/` are relative to the Taketwo folder:
`${CLAUDE_PLUGIN_ROOT}` when Taketwo is installed as a plugin, otherwise two folders above
this skill. Read Taketwo's main `SKILL.md` there first if it is not already loaded.

Choose an example that resolves the current scene's uncertainty. Read its related
image and video stages together; inspect the linked output when judging the result.
These are collected external examples, not verified provider instructions or
Taketwo-approved recipes.

If the task names a technique rather than a creator or story, use the shared
[technique-to-example guide](../taketwo-reference-analysis/references/directing-examples.md).
Choose for the mechanism needed, then carry it into the current shot's request and
output check; similarity of subject alone is not a reason to copy a prompt.

## Useful reasoning

- Give each input a job: identity, place, product, composition, motion or style.
  A single image may already establish several. Extra sheets are useful when the
  planned views or interactions require information the existing inputs lack.
- Describe how the scene is recorded: viewpoint, operator or support, and what
  motivates a camera response. Keep the current reference's capture style; an HD
  studio presenter does not inherit an old phone's softness or shake.
- Connect intention to behavior and response. A line can change gaze, breathing,
  posture and the listener's reaction. An expression should change with the beat;
  permanent raised eyebrows do not create a performance arc.
- Coordinate events that depend on one another: action, contact, camera, speech,
  sound and the resulting state. Timing detail should solve a coordination problem.
  Check that the requested speech and actions can fit those windows.
- When source footage already contains the desired performance, a targeted
  transformation may preserve more than rebuilding it. State what changes and
  what stays. If coupled operations fail, isolate the failing part.

## Open the relevant case

| Current problem | Example |
|---|---|
| Natural solo performance and product handling | [Skincare](references/threads/2095179656802844727.md) |
| Two people, gaze targets and responses | [Street argument](references/threads/2095548188765905094.md) |
| Motion reference and precise physical attachment | [Fingertip panel](references/threads/2089310311396601892.md) |
| Preserve a take while changing an element | [Wardrobe/object edit](references/threads/2087917539703886126.md) |
| Camera operator and several views of one situation | [Road trip](references/threads/2102775755646337530.md) |
| Physical camera handoff, inherited motion, parallax and scale | [Thrown phone and dragon, posts 6–7](references/threads/2092203478378856509.md) |
| Character/location sheets, physical comedy and state | [Ostrich](references/threads/2102048574234370322.md) |
| Product animation and event-driven transitions | [Vector ad](references/threads/2092968802283852088.md) |
| Object-follow tracking through a process, with two-character action | [Pizza kitchen](references/threads/2108923765552009480.md), post 2 |
| Travel inside a still scene, reveal hidden surfaces and return to the opening | [Painting journey](references/threads/2109625040551755934.md), posts 3–4; [Last Supper rear-orbit variant](references/threads/2110709089710088537.md) |
| Selfie camera movement demonstrates the spoken point; a second speaker interrupts | [Beach selfie](references/threads/2111105993384022253.md), posts 3–6; reconcile its conflicting inputs |

For another case, use [the dated catalog](references/INDEX.md). For deeper reasoning,
read [the strategy analysis](references/strategy.md); [attribute questions](references/attributes.md)
help deliberate diagnosis, not routine form filling. Thread JSON beside each
Markdown file retains the captured post and media records.

Adapt the mechanism, then write one coherent request for the chosen provider.
Map reference tags to actual attachments. Reconcile conflicting stages; known
source defects are noted beside examples. Preserve current operator requirements,
including 9:16 video at maximum 720p and working stills sized through the
[production workflow](../taketwo-production/SKILL.md), regardless of archival settings. The collection
contains credited third-party work, promotional claims and unrecovered prompts;
its [manifest](references/manifest.json) distinguishes those limits.
