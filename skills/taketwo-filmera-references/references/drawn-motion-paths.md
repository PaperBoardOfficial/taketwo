# Draw a route on the reference image

Use when a camera or subject must follow a spatial route that prose leaves
ambiguous: a fly-through, orbit, climb, dive or reveal. The diagram guides motion;
it does not by itself create cinematic lighting, pacing or convincing physics.

## Existing example

[Dragon Ride · Golden Gate](templates/dragon-ride-golden-gate-seedance-2-5.md),
[P235 prompt](prompts/fm-3a953051bdfc017d.md), uses a red arrowed line over a bridge
photo. The dragon follows that route and the camera rides with it in first person.
It is a subject trajectory coupled to a POV camera, not a separate camera orbit.

[Open the actual annotated image](https://media.filmera.ai/u/b5688c5a-1b3c-42a2-a639-b306198bc855/p/b4a90fea-f53a-45cf-8947-9b70a5fccbd8/tpl/23927e86-7ba9-4fac-9344-5f638a7a6afa.jpg).
The [saved take JSON](templates/dragon-ride-golden-gate-seedance-2-5.json) at
`/nodes/9/takes/0/snapshot` includes it as attachment 4 alongside environment and
character references. The output is in the same take's `videoUrl`. The input image
and binding were inspected on 2026-10-10; output path fidelity was not assessed.

## Adapt it

1. Keep a clean scene reference and annotate a copy with a clear start, route,
   arrowheads and destination. Label whether the route belongs to the **camera**
   or **subject**; distinguish them if both move.
2. Attach the actual guide and needed appearance references. State their roles,
   then describe the few important beats, speed changes, camera height, viewing
   direction and final framing. A 2D arrow alone does not specify all of these.
3. Explain that the markings are instructions and must not appear in the footage.
   Review the motion, endpoint and any leaked markings in the generated clip.

Original, untested adaptation: “The clean image defines the scene. The annotated
copy defines only the camera route: start beside the doorway, move around the
presenter and settle facing her. She stays beside the desk. Keep her in view and
ease into the final framing. Do not render the arrows or labels.”

Use the provider's supported reference mode. P235 contains inconsistent reference
tokens (`@Image4 2` and later `@image 3`); map roles to the actual current attachments
instead of copying those tokens. Keep the chosen 9:16/720p output. Try this when it
clarifies the intended move, not as a required diagram for every shot.
