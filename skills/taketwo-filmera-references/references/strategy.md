# Filmera's prompting strategy

This is source-based interpretation, not a generation benchmark or a mandatory prompt schema. Open the linked original examples to inspect their exact text and inputs.

## Additional mechanisms from the 2026-10-16 collection

[Mulberry Boys](templates/mulberry-boys-30s-one-take.md) connects asset coverage to
a complete camera route: street, facade, room and car interior all answer a later
viewing requirement. The car appears before its occupants are revealed. This is a
useful source for staging discovery through camera movement; a list of unrelated
angles would not preserve that mechanism. Its sheet drafts and positions still
need reconciliation, and the saved output has not been playback-verified here.

[Falling for Fall](templates/falling-for-fall-starbucks-ad.md) separates time for
actors, floating products and camera. Freezing action creates a product-inspection
window while the camera continues to move, then the same interrupted action ends.
Its independent music prompt changes texture around the interruption, but its
times differ from the video prompt/takes. Align to the observed edit, not to the
assumption that all source drafts already agree.

[Porsche](templates/porsche-commercial.md), [Night Obstacle Run](templates/night-obstacle-run.md)
and [Static Shock](templates/static-shock-baby-and-bichon.md) show reference sheets
covering a changed state: a deployed wing, soaked hair, or changed hair/fur after
a gag. Select states the actual shot will need. State sheets, specified contact
geometry and a held reaction can be more useful than adding more generic beauty
portraits. These are interpretations of prompt text, not tested output claims.

## 2. Filmera: the strategy beneath the workflow canvas

### 2.1 It externalizes continuity into assets

The [Garlic Chilli template](https://www.filmera.ai/templates/c2f84ed8-d2cd-41f4-af6c-f837ca48045b) separates people, product and location. [Sitcom Dog](https://www.filmera.ai/templates/05f7cce7-faac-4e0d-affe-399835e64b4f) gives the drink and tin their own references. [Mochi](https://www.filmera.ai/templates/9d7375da-61c9-4943-9b78-0cc3735e3c28) includes wardrobe, product, set and typography assets.

The value is not the existence of a beautiful model sheet. It is that each asset answers a later production question. A product close-up calls for label/material detail; a rear view calls for clothing and hair information from behind; a handled object needs its size and relevant surfaces established.

**Essence:** build reference coverage for the actual shots. Avoid generating ornamental sheets whose views are never used. A portrait can be enough for one operation; another operation may require a clean front view rather than a multi-panel collage.

### 2.2 It establishes one shared space before dividing it into shots

[I, Robot](https://www.filmera.ai/templates/24c4f43f-a738-4efb-a009-33d7ac622058) contains two identity sheets, an empty room, and a combined staging image. The video text fixes seating sides, opposing gaze directions and the camera side of the table. Close-ups are different views of the same arrangement.

**Essence:** multiple people need a shared spatial relationship, not merely individually realistic portraits. For a street interview, the important unknowns include interpersonal distance, height relationship, which hand holds the microphone, where it points, what each person looks at and where the camera stands.

This is the most directly relevant correction for Taketwo's mismatched-eyeline failure. Increasing pores or improving lighting cannot repair a conversation whose two people appear to face different imaginary partners.

### 2.3 Coverage follows the same geometry

In the robot example, a close-up preserves the person's established screen direction. In [Off Season](https://www.filmera.ai/templates/c8e4cb0d-d9f6-48ea-a20e-021d73778e52), the other person's shoulder connects the close framing to the encounter. In the sitcom, the camera positions belong to an audience-side multi-camera setup.

**Essence:** choose camera changes that preserve or deliberately change the audience's understanding of the scene. A two-shot, over-the-shoulder, reaction and insert can each supply different information. More angles are not inherently better, and the standard axis convention is a useful tool rather than a universal ban on crossing it.

### 2.4 Acting is distributed through the body and through the cast

The robot sequence uses hands, posture, eye movement and a chest light. The human's confidence changes through visible behavior. Off Season directs listening and changing insistence. The sitcom links breathing to chest/shoulder movement, hands to held objects, and a controlled increase in vocal intensity to one specific discovery.

**Essence:** assign behavior to the whole person and to the listener. A silent participant should remain engaged in the shared situation. A speaking participant does not need continuous large gestures, but the frame should not behave like a photograph with a separately animated mouth.

Some Filmera text says to express emotion only through observable behavior while elsewhere naming emotions. I would retain **intent plus observable evidence**, not copy the prohibition on emotional language. A capable director can use both.

### 2.5 Props carry story and continuity

The sitcom locates the drink, bag, tin and puddle before their reveals. [Michelin Masterpiece](https://www.filmera.ai/templates/d7e94ab8-fbee-44ac-b822-bf4194b9acfe) tracks the transfer and later return of a chef's hat. [Challenge Show](https://www.filmera.ai/templates/2b957e1a-9af0-4745-a133-c17794f38351) distinguishes the participant's state before and after falling into water.

These examples describe a small evolving world. An object can be present before it becomes visible. A physical event changes the next shot's starting conditions. A held object cannot reset arbitrarily between angles.

**Essence:** track consequential state changes. For an interview, this may require only microphone position and speaker attention. For a product demo, include whether the package is open, where its cap is, what has been applied, and which hand is free. Keep this proportional to the scene.

### 2.6 Rhythm comes from information and reaction

Michelin's video direction varies between a measured setup, a fast activity sequence, a held reveal and a slower payoff. The sitcom deliberately gives a visual discovery time before the reaction. The robot's pauses alter the balance of the conversation.

**Essence:** pace is how quickly meaningful change arrives. Fast cutting cannot compensate for an unclear argument; removing every pause can erase the reaction that makes a person feel human. Taketwo should retain the user's energetic opening while allowing a short, purposeful hold where the audience needs to understand or feel something.

### 2.7 Sound belongs to the event, not just the soundtrack

Filmera often specifies the audible consequence of a particular contact or movement. The sitcom places audience reactions at particular jokes. Other templates supply separate audio requests. This is different from placing generic whooshes over every cut.

**Essence:** make sound clarify action, emphasis and rhythm. A microphone's perspective should agree with the scene, and a voice must remain understandable. Source examples that forbid background music are choosing a treatment; they do not establish a rule for all ads.

### 2.8 A storyboard is a planning representation with its own limits

Michelin exposes a substantial image prompt describing a storyboard sheet: shot sizes, scene order, actions, expressions, locations and notes. That can help communicate intended coverage. Its paper texture, handwriting and decorative layout are presentation choices, not the production insight.

The same template contains an 18-shot video prompt and a 19-panel storyboard prompt with other differences. A storyboard attachment appears in the saved take inputs, but this does not make the two texts a single consistent specification.

**Essence:** use a board when it clarifies sequencing or composition. Reconcile it with the actual video request. A polished board that disagrees with the request adds ambiguity; it does not remove it.

### 2.9 The strongest asset is a traceable prompt/input/output relationship

Filmera exposes current node text, saved snapshots, attachments and media. These allow closer inspection than a social post showing only an impressive clip and a claimed prompt. However, they can disagree. An uploaded or selected take is not necessarily a verified successful run of the current node text.

**Essence:** retrieve the specific example as a connected record. Inspect the saved prompt and attachment list belonging to the output, then compare the relevant behavior in the output. Do not merge every draft in a template into a request.

