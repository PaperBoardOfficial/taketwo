# Designing a real-sounding everyday voice

Distilled from the [official guide](prompts/elevenlabs-official-examples.md), [GitHub projects](prompts/github-community-prompts.md),
[Reddit/X](prompts/community-reddit-x-2026-10.md) and [our own case](prompts/taketwo-pool-ad-goggles.md). Each rule cites its
evidence. These are working hypotheses to audition, not guarantees.

## Why stock voices sound like "voice actors"

Practitioners hear "a very specific polished narrator timbre underneath almost everything" ("same guy with different
textures"), and say v4 "strips away accents", "washes away" gravel and drawls and over-acts emotion (Reddit, Oct 2026). Our user
rejected two library voices as "too deep" and "too perfect". Design from scratch, describe the person rather than a sound
preset, and leave out the words that summon the narrator.

## The description: engineering first, persona last

Order from voice-forge (otherwise previews drift to male or narrator defaults), slot names from the official format:

```
Native <language>, <regional variant> (not <wrong variant>, not <wrong variant>). <Gender>, <age range>. <Quality>.
<Pitch and timbre: light/thin/nasal/breathy/raspy ... and what it is NOT: no chest resonance, not deep, not booming>.
<How the sounds are made: vowels, consonants, rhythm, e.g. "rounded long O's", "drops his g's", "words run together">.
Persona: <2–5 words, an everyday situation>. Emotion: <2–3 adjectives>.
<One sentence on how he talks to people: "like he's talking to friends", "not performative, not a radio announcer, not a
narrator, just a regular guy">.
```

- **Negations carry signal.** "Not a radio announcer, just a regular bloke" (Perth); "not Swedish, not Danish" (voice-forge);
  "Never sweet, never announcer-like" (corosolto); "no softness ... nothing neutral" (corosolto). Name the sound you keep getting.
- **Situation beats adjectives:** "phoning from a worksite smoko, not a call centre", "a bloke who owns a country pub",
  "talks like the women selling at a rural feira". Use cultural archetypes, never a real person.
- **Accent through mechanics, not just a place name:** "rounded long O's and a sing-songy lilt" (Reddit), "heavy nasal twang,
  wide open vowels, hard t/d" (corosolto). "Thick" in the prompt comes out moderate; lean harder than seems necessary.
- **Explicit timbre fixes drift:** to stop squeaky women, "fuller resonance in the lower register, ... never whispery or
  breathy" (Reddit). To stop baritone men, use the inverse: "lighter and higher than you'd expect, no deep chest resonance"
  (our accepted v10).
- **Don't use FX words** ("phone", "echo", "reverb", "tape"); they degrade quality (official). Describe the person, not the
  microphone.
- **Quality word, a trade-off:** "Perfect/Studio quality" gives a clean voice that converts and clones well (voice-forge) but
  sounds polished. Leaving it out, or "Ok/Good quality" (official ladder), sounds less produced but can bake in room noise.
  For an STS target, try "Good quality" first; never use low-fi or voicemail looks.
- **Minors are blocked:** "boy", "kid" or "teen" returns 403. Write "youthful-sounding adult" (corosolto).

## The preview text is the performance (most underused lever)

- The official guide calls it a "performance script"; longer is "more stable and expressive". voice-forge says pace "is mostly
  determined by the sample_text's punctuation and length ... adjust the sample_text, not the prompt". Aim for 200–600 chars.
- Write it in the character's own words, with the imperfections real people have: a restart ("we build to, to UPLIFT!"), a
  filler ("ya know what I mean?"), a half sentence, a laugh or exhale (`[laughs]`, `[lip smacks]`, `[exhales]`, the official
  entrepreneur example). Frydberg: "Put the imperfections in: interruptions, half sentences, a restart or two."
- Spell the dialect you want ("gonna", "y'know", "somethin'"; corosolto: "the pronunciation comes from the spelling").
- Include the risky sounds and words of the real script so you hear them early.
- End on a definite statement; a trailing "?" or "..." pushes toward uptalk (voice-forge).
- Keep the words believable for the persona. The model reconciles a mismatched preview into something unnatural (official).

## Scene and state: three separate layers

The same person sounds calm in a cafe and winded after a dunk, but those are different voice settings. Keep the layers apart
(see the cafe/gym/pool table in [believable character voices](../realistic-voices.md)):

1. **Identity, in the Voice Design description:** who he is. Never bake in a temporary state ("breathless", "wet", "tired")
   or a room ("echo", "reverb", "phone" degrade the design; official guide). A voice designed breathless is breathless in every
   scene. The preview text can show his range (calm line, surprised line), but the description stays state-free.
2. **State, per line:** what he is doing now and has just done, how he feels, whom he addresses, how far the mic is. Ground
   exertion in the visible action, not the location: being wet or standing by a pool does not make someone breathless; being
   dunked and surfacing does, briefly. Put the effort in the first phrase and let it ease as he recovers; avoid panting on every
   line (practitioners report v4 drifting breathy or whispery when over-directed).
   - TTS: v4 tags at the moment it changes, e.g. `[catching his breath] Wait... [curious] how are you even finding all this?`,
     `[coughs]`, `[exhales]`, `[gasps]`.
   - On-camera STS: the take's own performance carries state, so direct breath and effort in the **video prompt** (visible
     breathing, a cough, wiping water) or in a human guide read. STS will not add breath the take does not have.
3. **Acoustics, in the mix:** match the room the picture shows. A clean studio voice in a kitchen "gets clocked in the first
   second" (Frydberg). Outdoor pool: dry and open, no reverb, water lapping and outdoor ambience under the voice, slightly
   distant mic. Tiled indoor pool: bright short reverb. Cafe: small-room reflections plus a low chatter and cup bed. Keep
   dialogue intelligible, and don't add noise as a realism hack.
   Keep a bed barely audible: our user heard an outdoor ranch bed 20 dB under the voice as background noise ("it should be
   reduced a lot"); about 33 dB under replaced it (2026-10-15, a news-style ad, v6).

## Parameters and audition

- Model `eleven_ttv_v3`. Run the same prompt at two guidance values: low (≈ 5, the API default, freer and more natural) and
  ≈ 30–40 (the official everyday examples are published at 35–40%; corosolto used 40 to make an accent stick). Try 2 seeds.
- Screen previews for obvious misses (ASR of the risky words, wildly wrong register), but **compare the finalists on the
  same line**. Previews read different content, and laughs and pacing move the numbers: a v11 design rejected as deeper
  (122 Hz) was in fact the brightest (829 Hz centroid, 0.44 body share). Read finalists through `audio_view view` and
  `profile`, check that the cast are different people with `audio_view distinct-voices` (same sentences, same model), then give the user the files. You cannot hear them. Turn the user's feedback into intensified wording for the next round, as corosolto did ("more hoarse" became
  "Much raspier ... BROKEN crone voice").
- After saving, performance comes from direction. On v4, use short tags and tone them down if they overact ("[moderate
  drama]", "[calm]" without "!"), cap whispers, and let lines overlap or cut in during the mix (radio-drama finding). Designed
  voices can be "less performative on v4" (official FAQ); compare v3 for one-word reactions.
- For on-camera speech converted with STS, the take's own performance carries timing and pitch movement; the designed voice
  supplies identity and texture. Recheck risky words after conversion with several ASR models (Goggles case: one seed blurred
  "sued" into "suit").

## Template, everyday contestant (tested in v11, not adopted)

Result: at guidance 5 and 35 (6 previews) this measured 122–136 Hz median, **deeper** than the accepted v10 Goggles design
(174 Hz, more pitch breaks), so v11 kept v10. One preview at guidance 35 jumped to 302 Hz (falsetto-like). Likely causes: "big"
and "early 30s" pulled toward chest voice despite the negations, and the long, relaxed preview lowered the register. Start from
the accepted examples in [the pool-ad case](prompts/taketwo-pool-ad-goggles.md) (Goggles v10 and the host), and treat
this template as a structure example only.

> Native American English, general American (not Southern, not New York). Male, early 30s. Good quality. Light, slightly
> nasal mid-high voice with a thin breathy edge and no chest resonance: not deep, not baritone, not booming. Loose casual
> articulation, drops his g's, words run together, voice jumps up and cracks when he's caught off guard. Persona: big goofy
> regular guy at a backyard pool party. Emotion: surprised, sheepish, playful. Talks like he's goofing around with friends:
> not performative, not a voice actor, not a narrator, just a regular dude.

Preview (in-character, about 330 chars):
> [laughs] Zero, man. I— I've never sued anybody. Like, ever. Wait, eleven?! No way... [nervous laugh] okay, okay. Ohhh, it's
> warm! It's actually kinda warm. [exhales] This again? Really? Class action. Obviously. How?! Dude, how are you even finding
> all this? I'm just standin' here gettin' dunked.
