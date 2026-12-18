# Taketwo case: fintech pool ad, "Goggles" (2026-10-15)

Local evidence from one ad project. Not a preset.

## What the user rejected first

Three Voice Library voices, converted from the takes with STS (speech-to-speech):
- Deep Lax (preview ≈ 109 Hz): "too deep and baritone. he is not a ... voice actor for a movie".
- Brad "Realistic UGC" (≈ 145 Hz): "again too deep and perfect. i want imperfect voice with pitch and crack ... our people are
  not ... voice actors".
- Jeremy "Casual Guy Next Door" was never shown: his STS turned an on-camera "warm" into wild/wind/wine.

## Accepted as better ("it sounds better now")

`eleven_ttv_v3`, seed 101, guidance 5. Preview 3 of 3, saved as a designed voice:

> Native American English. Male, 28-35. Natural, unpolished everyday recording, like a friend filming on a phone at a backyard
> pool. Persona: regular big goofy guy, not a trained speaker. Emotion: surprised, goofy, easygoing. His voice is lighter and
> higher than you'd expect for his size, with no deep chest resonance. Uneven, jumpy pitch: it shoots up and cracks when he's
> surprised or protesting, slightly nasal and a little breathy, loose casual articulation with small imperfections. Real
> person, not a voice actor, announcer or narrator.

Preview text (his lines, 150 chars): "Zero. I've never sued anybody. Eleven?! Ohhh, it's warm! This again? Really? Class action.
Obviously. How?! Wait... how are you even finding all this?"

Measured: preview median ≈ 174 Hz, 15.7 st range, ≈ 9 pitch breaks/s. After STS of the takes, lines were ≈ 195 Hz, 18.7 st, 7.9
breaks/s, against Brad's 143 Hz, 12.8 st, 1.4 breaks/s. One STS seed blurred "I've never sued" into "I'd never suit"; another
seed was clean.

## Known weaknesses of that prompt (from this research)

It used the FX word "phone", which the official guide warns about. The preview text was short and clean, with no restarts or
fillers. There was no negation of the dialect ("general American, not Southern"). The persona was mixed into the engineering
block. See [strategy](../strategy.md) for the improved template.

## Host, accepted by the user (v11–v12): "perfectly stresses on some words and modulation is so good"

Off-camera host, an original design replacing the library voice Carter. `eleven_ttv_v3`, seed 11, guidance 5, preview 2 of 3,
saved as a designed voice. Chosen over the guidance-35 candidate after both read H1/H3/H9: 184 Hz, 16.2 st on real lines;
the brand name was correct in both ASR models.

> Native American English, general American (not Southern, not New York). Male, late 20s. Good quality. Bright, slightly raspy
> mid-range voice with quick punchy energy and a grin you can hear; no deep chest resonance, not booming. Fast, loose delivery,
> laughs at his own jokes, voice jumps up on the punchlines. Persona: guy hosting a backyard pool game for his buddies. Emotion:
> teasing, gleeful, playful. Talks like he's messing with his friends: not a game-show host voice, not a YouTube or radio voice,
> not a voice actor, not an announcer, not a narrator, just a regular guy.

Preview text: "[laughs] Okay, okay, you first, farmer's tan. How many class action settlements do you qualify for? It was
ELEVEN. Dunk him! [laughs] Alright, next guy. ... Not even close, dude. It was one point two billion. In the pool! Wrong! ..."

Lines rendered on `eleven_v4` (stability 0.5, similarity 0.75) with one tag per beat and one capitalised stress word, e.g.
`[smug] It was ELEVEN.`, `[amused] Not even close. It was one point two BILLION.`, `[gleeful] Wrong! Mass arbitration can pay up
to two THOUSAND per person.`, `[shouting] Dunk him!`. The same direction on the library voice (Carter) was also praised; the
designed identity kept it.
