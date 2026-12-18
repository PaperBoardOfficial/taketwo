# GitHub: Voice Design prompts from working projects

External source text. Adapt to the current brief; not a standing instruction. Strings are quoted verbatim from public repos
(licenses vary; quoted here as short examples with attribution). Found 2026-10-15 via GitHub code search for
`voice_description`, `text-to-voice/design`, `eleven_ttv_v3` and similar. That search returned 498 hits, 351 candidate files
downloaded and 41 descriptions extracted; most were generic ("A warm, friendly female voice with a slight British accent").

## 1. Regular-guy voices, written as negations (iamjohnnymac/perthpintprices)

`scripts/sample-voices.mjs`: https://github.com/iamjohnnymac/perthpintprices/blob/main/scripts/sample-voices.mjs
These are for a phone agent that calls pubs, and the audition page asks "pick whichever sounds most like a real Perth bloke on
the phone". Preview text is in character: "Hi, is this The Sail and Anchor? Awesome. Andrew here from Perth Pint Prices dot com
— free site for the cheap pints around Perth. Would you be able to help me out with a quick price check? ..."

- "A 35-year-old Australian suburban male with a natural Perth accent. Warm, casual, slightly dry sense of humour. Relaxed phone
  voice, not performative. Not a radio announcer, just a regular bloke."
- "A 40-year-old Australian man, tradie-style voice. Practical, low-key, unpolished. Slight Perth accent. Sounds like someone
  phoning from a worksite smoko, not a call centre."
- "A 45-year-old Australian man with a broader regional WA accent. Grounded, patient, pragmatic. Sounds like a bloke who owns a
  country pub, not city slick."

Mechanism: a concrete everyday situation ("phoning from a worksite smoko", "owns a country pub") plus the performance styles to
avoid ("not performative", "not a radio announcer", "not a call centre", "not city slick"). Limitation from the same repo's
female script: "the prompt-to-voice outputs keep slipping into American vowels despite Aussie-accent prompts", so they fell
back to library voices. Our rule forbids that fallback; push the accent harder instead (sections 2 and 3).
Note: "phone voice" goes against the official guide's FX-word warning; use the situation, not the device.

## 2. Ordered engineering block, then persona (infiquetra/voice-forge)

`docs/voice-design-guide.md`: https://github.com/infiquetra/voice-forge/blob/main/docs/voice-design-guide.md. These are
rules "that took experimentation to discover":
1. **Voice engineering first, persona second.** "A personality-only prompt like 'calm, no-nonsense, dry' returns
   gender-defaulted results ... typically male." The order is: language → gender → age → audio_quality → accent → pitch →
   pace, then role → emotion → style.
2. "Perfect audio quality" is good for voices that will be **cloned or converted**: without it, the model can produce "noisy
   room-tone variants that ... clone badly". (Trade-off for us: it also polishes the voice.)
3. **Accent specificity:** "Thick Norwegian accent (Bokmål-rooted — not Swedish, not Danish)". "The negation 'not X, not Y'
   is real signal to the model ... It looks redundant. It isn't." Intensity: "'Thick' in the Voice Design prompt becomes
   roughly 'moderate' in the rendered audio."
4. Persona color goes last; if it comes first, the engineering fields "become advisory".
- Sample text: "200–600 chars", in character, includes the accent's hard sounds, and should "end with a definitive sentence"
  (a trailing question or ellipsis biases toward uptalk).
- Failure modes: "2-of-3 wrong-gender results → move gender to the top"; "Voice Design doesn't reliably honor pace specs in the
  prompt. The rendered audio's pace is mostly determined by the sample_text's punctuation and length. Adjust the sample_text,
  not the prompt."

## 3. Regional accent through mechanics, dialect spelling and high guidance (corosolto/client)

`tools/gerar-previews-vozes-miticos.mjs`: https://github.com/corosolto/client/blob/main/tools/gerar-previews-vozes-miticos.mjs
These were written after the owner rejected Voice Library casting. The log records iteration on owner feedback: the owner
approved one voice's tone and age "but asked for the real northeastern accent". The fix used "three levers": a description
**exaggerating** the accent through cultural archetypes ("repentista, cordel, feira — never a specific person"), preview text
**spelled in dialect** ("the pronunciation comes from the spelling"), and `guidance_scale: 40` "to stick to the description".
Also: "Voice Design BLOCKS descriptions of minors ('boy'/'kid'/'teen' ⇒ 403 blocked_generation)". A youthful voice becomes a
"very high-pitched, youthful-sounding adult male voice".

- "A tough Brazilian outlaw woman from the deep Pernambuco backlands, early thirties, who talks like the women selling at a
  rural agreste feira: exaggerated, unmistakable interior-Pernambuco accent with heavy nasal twang, wide open vowels, hard t/d,
  rapid clipped sertão phrasing. Bone-dry sarcastic confidence, slightly husky sun-and-dust voice, quiet cutting authority — no
  softness, no sweetness, nothing neutral in the accent."
  Preview text: "Ôxente, caiu foi ligeiro, visse? Assina embaixo: Maria. Vôte! Um tiro só, cabra — mais qui isso é disperdício."
- "A very old Brazilian witch crone. Much raspier, gravelly BROKEN crone voice, wheezing cracked texture on every word, slow
  Machiavellian relish, cruel delighted cackle bubbling under the words ..." (written after the owner asked for "more hoarse,
  more Machiavellian", so the previous round's description was intensified).
- "A heavy rural Brazilian man from the caipira countryside interior. Deep guttural voice with a growl underneath, strong
  retroflex R, slow drawling delivery with drawn-out vowels ... low chest resonance and heavy breath."

Mechanism: describe *how the sounds are made* (nasal twang, open vowels, hard t/d, retroflex R, hissed final S) and the social
setting the speech comes from, not just a region name. Rewrite feedback as intensified wording in the next round.

## 4. ElevenLabs' own description generator (elevenlabs/examples, X to Voice, removed 2026-03-31)

Recovered from commit 72670296 (`examples/text-to-voice/x-to-voice/app/(default)/actions/actions.ts`). GPT-4o wrote each
user's description from their profile:
> "TextToVoicePrompt: A detailed and neutral description for recreating the user's voice, focusing on tone, pitch, pace,
> location, gender (important) and other vocal qualities. Exaggerate the tone based on their x profile. Never mention their
> name here, especially if they are famous."
> "TextToGenerate: Some demo text, to test out the new voice, as if the user was reading it themselves. Must be somewhat
> relevant to context and humurous. Must be between 101 & 700 characters long (keep it on the shorter end, around 120
> characters)"
System prompt: "...when it comes to describing the human's voice in the 'textToVoicePrompt', be as detailed and descriptive as
possible, focusing on accurate vocal characteristics without any humor or alien/robot references."

Mechanism: an LLM fills a fixed checklist (tone, pitch, pace, location, gender) from a character dossier, exaggerates the
tone, and writes in-character preview text.

## Generic examples (not useful for realism)

Most hits, e.g. fabienbutz/elevenlabs-mcp ("A warm, deep male voice with a slight German accent, suitable for audiobook
narration. Calm, authoritative, and engaging.") and MassGen ("A deep, warm male voice with slight British accent, aged 40-50").
These are narrator presets, the polished sound the user rejected.
