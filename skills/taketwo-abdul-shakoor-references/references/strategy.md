# Abdul's prompting strategy

This is source-based interpretation, not a generation benchmark or a mandatory prompt schema. Open the linked original examples to inspect their exact text and inputs.
## 1. Abdul: the strategy beneath the recurring headings

### 1.1 He separates who/where from what happens

Several threads establish a person, establish a place, combine them into a first frame, and only then describe motion. These are different decisions:

| Input | The uncertainty it can resolve | What it does not automatically establish |
|---|---|---|
| Identity photo or character sheet | Facial structure, hair, wardrobe and useful alternate views | Where the person stands in this shot or how they behave |
| Location plate or sheet | Room geometry, landmarks, materials and lighting context | Which participant looks at whom |
| Product/garment/detail image | Shape, label, material, scale and distinctive details | Correct handling, readability throughout motion or factual claims |
| Composed first frame | Camera position, visible body, people/prop placement, opening posture and look | The later performance or continued continuity |
| Motion/video reference | Existing timing, movement, camera path or complete performance | Which appearance should replace the original, unless explicitly assigned |

His [October 9 character workflow](https://x.com/abxxai/status/2108573274615816231) separates identity, environment, initial composition and video direction. The [October 7 try-on workflow](https://x.com/abxxai/status/2107847831168196890) adds clothing and a label detail because they become objects of attention in the performance.

**Essence:** use an input to settle a particular ambiguity. The inference for Taketwo is to choose references according to the planned shot. A simple solo shot can already contain person, clothing, room and lighting in one image. A second actor or a newly handled product can create reasons for more inputs. Requiring every sheet in every project would lose this purpose.

### 1.2 The camera is a physical participant

His [road-trip thread](https://x.com/abxxai/status/2102775755646337530) describes who records, where that person sits, and how the camera responds. His [motel thread](https://x.com/abxxai/status/2103500130066518199) distinguishes a supported phone from the later hand-held view. The movement belongs to a physical setup rather than an unspecified floating camera.

That carries several linked attributes:

- The recording device and its plausible image characteristics.
- The operator, support, occupied hand and distance from the subject.
- A reason to pan, move closer, react late, or lose focus briefly.
- What the camera can see from that position.
- How exposure and focus respond when the scene within the frame changes.
- How microphone distance and handling affect sound.

**Essence:** believable camera behavior is causal. Small drift because someone is holding a phone is coherent; adding random shake to a broadcast anchor is a different creative choice. For Sarah, preserve the clear studio capture and direct a physically engaged presenter. The useful abstraction transfers; the old-phone defects do not.

### 1.3 He describes performance as an evolving interaction

The [London argument](https://x.com/abxxai/status/2095548250791334231) connects each spoken turn to a change in gaze, posture, facial tension or response. The man listens and hesitates; the woman notices and reacts. The dialogue and environmental joke progress together.

This differs from listing independent attributes such as frown, smile, lean and blink. An isolated expression has no reason to begin or stop. In a connected performance, the actor hears something, changes their interpretation, moves, and responds. The observer sees a person reacting.

**Essence:** intention → visible behavior → response. For a news presenter, the equivalent could be a direct opening, a brief forward lean on the important consequence, a restrained change in expression, and a deliberate release. Which behavior to use should come from the reference and line meaning. Continuous raised eyebrows or permanent intensity flatten the performance.

### 1.4 Timelines coordinate events that must meet

In the [boat example](https://x.com/abxxai/status/2106036847470354881), movement through the set, framing changes, dialogue and the handoff to another speaker are organized in time. In the [panel-motion example](https://x.com/abxxai/status/2089310424487604447), the depicted panel follows fingertips through specific phases. Timing expresses relationships, not just duration.

The useful questions are:

1. What is the opening state?
2. What event changes it?
3. What camera, body, prop and sound responses belong to that event?
4. What state should survive into the next beat?

**Essence:** specify timing where coordination matters. A complicated interaction may benefit from several windows. A simple talking-head line may need only an energetic opening, an emphasized word and a clean ending. Exact timestamps in a request are targets; the returned video still needs inspection. Millisecond-looking prose is not a guarantee of millisecond control.

### 1.5 “Realism” is divided among surface, behavior and capture

The [skincare example](https://x.com/abxxai/status/2095179707767767109) connects skin texture, gel behavior, handheld capture, tired delivery and product use. The intended feeling comes from their agreement. It does not come from skin detail alone.

I separate four layers when interpreting these examples:

| Layer | Typical decision | Failure if treated alone |
|---|---|---|
| Appearance | Skin variation, hair, clothing and a reference-grounded face | A convincing photograph with a frozen body |
| Performance | Breathing, attention, weight, gestures, vocal intention | Busy movement without a coherent person |
| Capture | Device, light, optics, motion and microphone perspective | A degradation filter on implausible footage |
| Interaction | Contact, listening, turn-taking and responses | Two believable individuals who never share a scene |

This is an analytical framework derived from the examples, not a measured quality formula. It explains why changing only Sarah's face could leave the video feeling artificial, and why more noise would not fix disconnected shoulders or bad eyelines.

### 1.6 Specific physical details make an action legible

In the skincare prompt, the cosmetic changes shape under pressure rather than acting like painted skin. The panel example attaches an effect to actual finger positions. The [knight/dragon sequence](https://x.com/abxxai/status/2092203478378856509) ties camera motion to a thrown device and its landing.

**Essence:** describe the interaction that matters: what supports the object, what contacts it, what changes, and what persists. For ads, this often means the product remains in the same hand, the cap has somewhere to go, a microphone turns toward the current speaker, or a screen tap causes the relevant response. It does not require a physics essay for a static portrait.

### 1.7 Short edit prompts work because the source already contains the scene

His [targeted wardrobe/object edit](https://x.com/abxxai/status/2087917563883974767) identifies what changes and explicitly preserves performance, timing, camera and audio. His [September 9 thread](https://x.com/abxxai/status/2097698892838309973) gives short person-replacement instructions using the existing video.

The distinction matters: a transformation prompt can be short because the supplied clip contains much of the information. Rebuilding the same coordinated performance from a still and a short adjective list asks the model to invent that missing information.

**Essence:** when an approved performance exists, consider a narrowly scoped transformation before reconstructing everything. The appropriate operation could be an audio repair, lip-sync patch, person swap, background change or ordinary edit. Capability, artifacts and cost still depend on the actual model and source.

### 1.8 The workflow sometimes simplifies after failure

The [panel-motion thread](https://x.com/abxxai/status/2089310311396601892) reports separating two motions into two generations after the combined attempt was poor. The targeted-edit thread suggests separating recoloring from object replacement if the combined result is inconsistent.

**Essence:** reduce coupled uncertainty when a result fails. Keep what worked and isolate the failing operation. This is stronger evidence of a useful process than repeated claims that a single generation always succeeds. It remains the author's reported experience, not an independently reproduced experiment.

### 1.9 Animation uses anticipation and consequences to make the sequence readable

The [ostrich/coconut thread](https://x.com/abxxai/status/2102048574234370322) establishes a character's proportions and expressive range, then a location with landmarks and props. Its video prompt connects an attempted solution, a physical consequence and a reaction. Repeated framing makes the untouched coconut recognizable; different failed attempts escalate the problem; the final still reaction supplies the payoff.

**Essence:** keep the audience oriented while changing the situation. The useful attributes include silhouette, attention, anticipation, contact, follow-through, a held reaction and persistent damage. These can guide a product demonstration or visual analogy as well as animation. Copying the animal, animation brand names or exact number of cuts is unnecessary.

The published timing is not wholly feasible as written. It requests an unhurried eight-word narrator line in 1.1 seconds and another eight-word line in 0.7 seconds, about 436 and 686 words per minute respectively. Those windows contradict the stated delivery. This is a useful case of **good directional ideas inside an unready production request**. Its identity and timing assertions should be checked, not treated as guarantees.

### 1.10 Product motion design is another mode, with different priorities

The [flat vector beverage ad](https://x.com/abxxai/status/2092968815424680415) assigns a visual event to each short interval: reveal, product formation, launch, impact, opening, fizz, typography and brand hold. Sounds are tied to those events. Shape, color, motion and audio keep the product recognizable while the treatment changes.

**Essence:** an editing treatment can have its own visual logic. A launch can motivate an impact; opening the product can motivate the next full-frame transition; the final held composition can resolve a busy sequence. This is a different brief from a believable phone presenter.

The same prompt illustrates why detail requires editing: a restricted blue/red/white palette later introduces yellow stars, and a 0.8-second interval asks for three half-second flashes. Its constant motion and flash cuts are unsuitable defaults for Taketwo, given the user's rejection of distracting strips and glitches. Borrow the relationship between events, not the effect inventory.

### 1.11 New cases: motion can explain the subject, not merely decorate it

The October 16 refresh adds four examples covering three mechanisms. These are interpretations of the
published prompts, not verified descriptions of everything the outputs achieved.

- **Follow the object through a process.** In the [pizza kitchen](threads/2108923765552009480.md),
  dough carries attention through sauce, toppings, oven and a finished-product
  reveal. Anticipation starts the flight; camera tracking preserves the object
  while materials change. The launch and payoff are separate shots. Its
  music-forward mix belongs to a dialogue-free piece, not a narrated ad.
- **Make the camera discover an existing emotion.** In the
  [painting journey](threads/2109625040551755934.md), the figures stay still while
  the camera passes near objects, reveals hidden sides and travels to a face.
  Foreground occlusion, changing perspective and focus transfers distinguish
  volumetric travel from a zoom across a flat image. A slower moving close-up
  lets the expression register; a return to the original axis aims to close the
  loop. The [Last Supper variant](threads/2110709089710088537.md) adds a rear orbit,
  a window view and a reverse view of the table. Check physical clearance behind
  the subject; this closely related adaptation is not independent validation of
  the method. Exact endpoint matching still needs verification.
- **Let movement demonstrate the spoken claim.** In the
  [beach selfie](threads/2111105993384022253.md), the phone physically approaches
  skin, tilts toward light and rotates to show the environment during the related
  lines. A second character enters from a defined place without taking the phone;
  a silent shared look supplies the reaction. Physical mic distance and phone
  auto-exposure respond to the same moves. This transfers as coordinated
  demonstration, not a requirement for shaky or low-quality footage.

The latest thread also shows the limits of copying detailed prompts: its first
frame repeats malformed prose and changes the sheet's clothing, it references an
unprovided fourth image, and the attached video's reported aspect ratio differs
from its request. Read the case notes, reconcile the accepted inputs and test the
defining action. More headings or a famous model's name do not resolve these
contradictions.

