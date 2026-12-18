# Presenter images: observed results

Dated observations from Taketwo projects, not provider guarantees. Recheck current models and inspect each output.

## Face restore from a soft video frame (three-checks, 2026-10-21)

Source: a 720x1280 frame of the VAD17 presenter (face detail 23, Laplacian variance at 256 px). Kie image-to-image at
the 1K tier, same restore prompt, downsampled to 720x1280:

| Model | Face detail | Structure difference from the source |
|---|---|---|
| `gpt-image-2-image-to-image` | 94 | 7.9 |
| `gpt-image-2-5-flare-image-to-image` | 88 | 7.9 |
| `gpt-image-2-5-sunburst-image-to-image` | 103 | 6.6 |

Sunburst kept the face closest and was used. One source image was compared; treat it as a starting point, not a
ranking. The user had pointed out that GPT Image 2.5 was available ("you didnt use the gpt image 2.5 properly").

## Realism words that invent features

Restore and video prompts that asked for "visible pores and a few light freckles" gave the presenter dense freckles
he does not have, and CAS sharpening made them more visible (user: "why are there too many freckles on his face").
"His skin is clear and even like in the source images: no freckles, no spots and no added marks; keep only faint
natural skin texture" fixed it and measured closest to the source (structure difference 4.6).
