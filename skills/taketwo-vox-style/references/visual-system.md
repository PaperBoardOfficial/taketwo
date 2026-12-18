# Construct the image before applying a look

## Asset sheet and layer order

Use assets that have distinct jobs. An asset sheet can be a small table in the
project notes, not a separate database:

| Asset | Job | Preparation / shared constraint |
|---|---|---|
| Paper or photographed surface | Continuous visual ground | Fill viewport plus motion overscan; no conspicuous tiling seam |
| Store, desk, boat or window | Place and foreground occlusion | One image supplies back and front; identical crop and transform |
| Person or meaningful object | Subject | Transparent cut-out with a deliberate foot, hand or base anchor |
| Offset silhouette | Print separation | Duplicate the subject's exact alpha; fill a single accent color |
| Ground shadow | Contact and depth | Derive from the same silhouette; attach to feet/base |
| Page, receipt, phone or newspaper | Evidence / explanation | Real source when evidentiary; code-drawn copy for an illustration |
| Number, annotation or chart | Precise meaning | Actual typesetting and verified data, separate from image generation |

Typical back-to-front stack: paper → distant scenery → object's back → shadow and
subject → object's foreground lip → explanatory graphics → finish. Put a shadow
on its receiving surface; this may change its place in that stack. Captions and
important labels can live above heavy grain or weave to retain clarity.

Do not collect unrelated decorative images to fill every slot. One good photograph
can supply the back plate, foreground mask, cut-out and palette. Separately moving
parts need separately prepared layers; merely duplicating a full rectangular photo
will leave opaque backgrounds covering the scene.

## Alpha, borders and photographic detail

Keep original assets; work on derivatives within the current Taketwo image bounds.
An image model's minimum native size is an intermediate, not permission to raise
the delivery resolution. Inspect the final-size derivative for hair, fingers,
glasses and lettering. Texture should not conceal a poor mask or an enlarged
thumbnail.

Prefer existing alpha or subject segmentation when possible. For an image without
alpha, identify its actual background before choosing a key. White-keying can
erase a shirt or phone screen. A green key needs edge cleanup without bleaching
other colors. Flood filling from the corners can work on a plain backdrop, but
retaining only the largest connected component can remove separate hands, props
or strands. Inspect over both light and dark backgrounds at the intended size.
An RGBA file does not establish that the alpha is useful.

For a sticker edge, expand the subject alpha slightly, subtract the original, and
fill the ring with paper white. For a printed offset, tint a duplicate alpha and
translate it underneath the original. The duplicate must share the original's
bounding box, crop and pivot; independently trimming their transparent margins
changes the alignment. A torn-paper edge and a soft contact shadow serve different
purposes. Keep the edge roughness designed, not a fringe from failed extraction.

The archive's subjects often have monochrome newspaper contrast while the world
retains accent colors. Preserve facial midtones and recognizable features before
adding a halftone. Thresholding a face into two tones can destroy the detail that
made the photograph convincing. A print effect is an artistic choice; it is not
an instruction to degrade every human reference or the exported video.

## A palette with roles

These are **historical style tokens**, useful when this particular look fits:

| Role | Documentary collage | Chart variant |
|---|---|---|
| Paper | `#DAD9D5` | `#F7F4EC` |
| Main ink | `#1A1A1A` | `#1C1B19` |
| Accent fill / hero bar | `#E04329` | `#E0674C` |
| Accent text | `#A32C14` | Derive a darker, readable version of the hero fill |
| Secondary data | Restrained supporting tones | `#A9BFD2` |
| Marker highlight | `#F2D14A` | `#FCE24A` |

Color that works as a large bar can fail as small lettering on paper. Check actual
text against the composited background, including the darkest grain and busiest
part of the photograph. Use a stable text band or scrim where needed. Reserve an
accent for the important comparison or phrase; coloring every item removes the
hierarchy.

Use type roles rather than importing every font in a kit: a strong headline face,
a readable supporting face, and at most a purposeful document/annotation voice.
Load the actual local font before measuring or rendering. The archive used both
serif editorial charts and condensed/sans collage headlines; they are different
treatments, not a demand to mix all of them in one scene.

Typeset source text, qualifiers and data. A newspaper can be made from rectangles,
columns, a real photo and selected readable lines. Mark a reconstruction as an
illustration when necessary; invented legal-looking copy is not documentary proof.
Attach a highlight to the phrase's measured bounds. A fixed-position yellow bar
will highlight empty space when the line wraps. On a moving or tilted document,
the copy, highlight and annotations share its transform.

## Finish as a set of layers

Build the image clean first. Add only the treatment that survives a side-by-side
comparison with the desired reference. The archive used these distinct mechanisms:

| Layer | What it does | Practical control |
|---|---|---|
| Paper | Stable physical surface | Enough detail to suggest fiber without obscuring small type |
| Rough edge / halftone | Print construction | Mask to selected objects; keep eyes, numerals and thin strokes readable |
| Grain | Integrates disparate assets | Test texture histogram, scale, blend mode and opacity together |
| Scanlines | Analog texture | Avoid visible bands or moiré at final resolution |
| Grunge | Aged marks | Keep stains off key words and data |
| Vignette | Focus | Preserve edges carrying information |
| Grade | Shared color response | Match source images first; avoid crushing skin and paper into one tone |
| Gate weave | Slight mechanical instability | Off by default: it reads as vibration ([held cut-outs](motion-recipes.md#held-cut-outs-continuous-bands-and-moving-light)) |

For reconstructing the old collage specifically, `documentary.md` records:
scanlines about 1.6 px high every 8 px with 0.7 px blur; inverted/brightened grain
at 0.55 multiply opacity; grunge at 0.16 color-burn; saturation 0.86, contrast 1.08,
sepia 0.16, brightness 0.95; an edge vignette reaching roughly 0.5 opacity. These
were for **1080-wide** output and particular textures. They are not a polished
720p preset. Start lighter, scale spatial values by `720 / 1080` when preserving
the same design, and inspect compression and text at delivery size. The chart
port uses a different grain strength.

Blend modes are not magic settings: black-on-white multiply, bright-on-black
screen, and neutral-centered overlay textures respond differently. Inspect the
actual plate; do not repeat the old comment that overlay grain is always invisible.
Screen removes black optically but does not create a reusable alpha mask for an
opaque object. For strict image-only work, generate grain, dust and light sweeps
in code or from still textures instead of importing animated stock overlays.

Film texture must not become the only motion. Return to the scene's reveal or
spatial relationship if turning the finish off exposes a slide deck.
