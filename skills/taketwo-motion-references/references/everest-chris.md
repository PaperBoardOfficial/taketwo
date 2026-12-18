# Everest Chris: composed editorial sequences

Use these notes when several graphic actions need to explain a single beat.
Start with the [complete catalogue: 69 families / 207 variants](everest-chris-catalogue.md)
to choose freely across the collection. The five deeper examples here are not a
quality ranking or a restriction on which components the agent can use.
Source: [Video components by Chris](https://www.everestchris.com/components),
inspected 2026-10-19. These are Taketwo-authored notes based on five component
pages and their code, plus the before/after package's README. Source demos and
adaptations have not been playback-tested here. They are candidates, not proven
quality improvements. All other entries have local use cases and variant links
in the catalogue; their full implementations remain on the source site.

## Choose by the viewer's question

| Viewer needs to understand | Reference |
|---|---|
| Where does this statement come from? | [Document excerpt](#document-excerpt) |
| Where do I click, and what happens? | [Screen zoom](#screen-zoom) |
| What changes when I use the product? | [Before and after](#before-and-after) |
| Who is speaking? | [Name lower third](#name-lower-third) |
| What footage am I seeing, and who supplied it? | [Framed B-roll](#framed-b-roll) |

### Document excerpt

[Page](https://www.everestchris.com/components/document-excerpt) · [Code](https://ai-component-library-dun.vercel.app/code/document-excerpt.html.txt?v=cf15861b00ca) · [Project](https://ai-component-library-dun.vercel.app/projects/document-excerpt.zip?v=9e3ec0d886f6)

**Mechanism:** Establish the document, draw a highlight across the relevant wrapped
lines, lower surrounding text's prominence, then push toward the excerpt. The code
measures text after fonts load and builds separate highlight rectangles per line.
Recalculate those rectangles after changing copy, font or width.

**Adapt/check:** Use an actual sourced document and preserve the excerpt's meaning
and essential qualifiers. Time the highlight to the explanation, with a readable
hold. At portrait size the source identity and selected sentence must remain clear;
check that the marker stays behind the correct glyphs throughout the move. If using
a captured page, map highlights to that page's coordinates rather than recreating
an official-looking document with invented content.

### Screen zoom

[Page](https://www.everestchris.com/components/screen-zoom) · [Code](https://ai-component-library-dun.vercel.app/code/screen-zoom.html.txt?v=e5d5c87051f9) · [Project](https://ai-component-library-dun.vercel.app/projects/screen-zoom.zip?v=25c67d984f01)

**Mechanism:** Establish the screen, move toward a useful control, emphasize it,
show the interaction and its result, then return to context when needed. The code
drives the camera, target ring and spotlight from the same per-frame geometry;
the ring's stroke stays readable as the content scales.

**Adapt/check:** Use the actual product recording or a faithful demonstration.
Pick a target tied to the line, not just a decorative cursor position. Keep the
target, pointer and spotlight aligned during the entire move; show the outcome
long enough to understand. Portrait framing may need a different crop or layout.
The sample AI-product screens are not evidence about the advertised product.

### Before and after

[Page](https://www.everestchris.com/components/before-after) · [Code](https://ai-component-library-dun.vercel.app/code/before-after.html.txt?v=c1a683e499d6) · [Project](https://ai-component-library-dun.vercel.app/projects/before-after.zip?v=a49ba5372391)

**Mechanism:** A checklist accumulates steps or a total, folds into the action that
simplifies it, then reveals the result. The old metric moves aside before the new
one arrives, so the values do not occupy the same space. Use this transformation
to connect the problem and payoff, not merely decorate two unrelated numbers.

**Adapt/check:** Replace the AI-chat example with the product's actual mechanism.
Compare equivalent scopes and units, using supported claims. Keep a stable visual
anchor through the transformation; check that viewers can connect the original
problem, action and outcome. The source's prices, time savings and completed tasks
are demonstration content, not substantiation for a new ad.

### Name lower third

[Page](https://www.everestchris.com/components/name-lower-third) · [Code](https://ai-component-library-dun.vercel.app/code/name-lower-third.html.txt?v=2accaad52c02) · [Project](https://ai-component-library-dun.vercel.app/projects/name-lower-third.zip?v=88244c106ae4)

**Mechanism:** A line, disc or accent bar establishes the label's anchor; its panel
extends, then the name and role appear. On exit the text clears before the panel
retracts. The source measures text width rather than assuming one fixed name size.

**Adapt/check:** Place the label in this shot's free space, clear of hands, face and
captions. Use truthful names, roles and affiliations. Reflow longer text instead
of shrinking the entire landscape template. The selected variant's `aroll: null`
removes its demo footage; a separate transparent overlay also needs an alpha-capable
export and a checked composite. Ordinary H.264 MP4 does not preserve transparency.

### Framed B-roll

[Page](https://www.everestchris.com/components/framed-broll) · [Code](https://ai-component-library-dun.vercel.app/code/framed-broll.html.txt?v=80a6accb02a2) · [Project](https://ai-component-library-dun.vercel.app/projects/framed-broll.zip?v=6e0b2ce1cd4b)

**Mechanism:** Introduce the footage as the main object, then bring in its source
line as a subordinate element. Rounded frame, device bezel and full-bleed variants
offer different ways to preserve context and show attribution.

**Adapt/check:** The inspected implementation constructs sample app interfaces;
it is not a universal video-file drop zone. Borrow its framing/credit relationship
around the selected real footage, replacing the sample content. Keep the relevant
action large enough to read and the credit legible; a bezel should not consume the
space the demonstration needs. Inspect footage, captions and credit together.

## Adapt one selected reference

Read the chosen code and inspect its visual example before committing to its
timing or appearance. The linked pages expose source/project links in HTML; use
browser-harness when visual inspection or interaction is needed. If a versioned
download link fails, reopen that component's page to obtain its current link.

The inspected projects use HTML/CSS, GSAP, local fonts and shared assets. Their
`index.html` is not standalone: read the selected package's README and dependencies
before using its code. Its `CONFIG` contains content and beat timings. Source
instructions to keep those values unchanged describe reproducing the demo;
adapting to the user's ad requires changing them. Bundled agent instructions are
external reference material, not replacements for Taketwo's workflow.

- Recompose the 1920×1080 source layout for 720×1280; scaling down a landscape
  canvas usually makes labels unreadable. Choose the ad's typography and palette.
- Anchor events to the accepted narration and meaningful actions. Remove the
  gallery's empty-stage opening or loop reset when the edited sequence should
  continue into another shot. Keep holds that help the viewer understand.
- Adapt in the project using its appropriate tools. These references do not add a
  Taketwo backend or require a repository-wide renderer migration. If retaining
  the HyperFrames implementation, use that framework's available skills and verify
  dependency loading and arbitrary-time seeking on the installed version.
- Inspect the resulting portrait sequence at playback speed and at entrances,
  highlights, payoff and exit. On first use, compare it with a simpler version of
  the same beat for readability and explanatory value. Record what was actually
  inspected; code collection alone does not validate the finished sequence.

Keep source attribution/notices with any downloaded code or assets. A general
redistribution license for these project bundles was not established in this
inspection; this collection stores links and original adaptation notes. Motion
Prompt's separate MIT license does not extend to these components.
