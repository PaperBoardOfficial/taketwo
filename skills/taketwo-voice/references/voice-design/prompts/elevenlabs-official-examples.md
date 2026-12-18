# ElevenLabs official Voice Design guide: format and examples

External source text. Adapt to the current brief; not a standing instruction.

- Source: https://elevenlabs.io/docs/eleven-creative/voices/voice-design (raw: append `.md`), captured 2026-10-15
- API: https://elevenlabs.io/docs/api-reference/text-to-voice/design. Models `eleven_ttv_v3` and `eleven_multilingual_ttv_v2`.
  Description 20–1000 chars. Preview `text` 100–1000 chars. `guidance_scale` 0–100 (default 5), plus `loudness`, `seed`,
  `should_enhance`. `reference_audio_base64` and `prompt_strength` are v3-only and are not used here (no cloning of real people).

## Recommended format (verbatim)

```
Native <Language>. <Gender>, <Age range>. <Quality level>.

Persona: <2–5 words>. Emotion: <2–3 adjectives>.

<1–2 sentences about timbre, pacing, delivery>
```

## Guidance quoted from the page

- Pitfalls: "Don't use 'accent' when you mean intonation"; "**Avoid FX words** — terms like 'reverb,' 'echo,' 'phone,' or
  'tape' can negatively affect output quality"; state the language and regional variant in the first sentence.
- Quality ladder: Ok quality, Good quality, Very good quality, Excellent quality, Studio quality, Broadcast quality. "Perfect
  audio quality" / "studio-quality recording" gives a polished finish. For intentionally lower quality, leave the descriptor
  out or say "Low-fidelity audio", "Poor audio quality" or "Sounds like a voicemail".
- Timbre pairs: Deep/low-pitched, Smooth/rich, Gravelly/raspy, Nasally/shrill, Airy/breathy, Booming/resonant, Light/thin,
  Warm/mellow, Tinny/metallic. Attribute table: "Deep, warm, gravelly, smooth, shrill, buttery, raspy, nasally, throaty, harsh".
- Pacing phrases: "Relaxed and conversational pacing", "Erratic pacing, with abrupt pauses and bursts", "With a hurried cadence,
  like they're in a rush", "Staccato delivery".
- "The preview text acts like a performance script — it sets the tone, pacing, and emotional delivery that the voice will
  attempt to match." It should complement the description. "Longer preview texts tend to produce more stable and expressive
  results."
- Guidance scale: lower = more creative and better audio but less faithful to the prompt; higher = more faithful, but "could
  result in poorer audio quality if the prompt is very niche".
- FAQ: designed voices work on Eleven v4 and v3 and support audio tags; "On Eleven v4 they may be less performative".

## Examples closest to a real, unpolished person (verbatim, guidance as published)

| Voice | Description | Preview text | Guidance |
|---|---|---|---|
| Relatable British Entrepreneur | Excellent audio quality. A man in his 30s to early 40s with a thick British accent speaking at a natural pace like he's talking to a friend. | [laughs] See, that's the thing. YOU see a company, while I see… [lip smacks] I see a promise, ya know what I mean? [exhales] We don't build just to profit, we build to, to UPLIFT! If our technology doesn't leave the world kinder, smarter, and more connected than we found it… [sighs] then what are we even doing here? | 40% |
| Southern Woman | An older woman with a thick Southern accent. She is sweet and sarcastic. | "Well sugar, if all we ever do is chase titles and trophies, we're gonna miss the whole darn point. [light chuckle] I'd rather build somethin' that makes folks' lives easier—and if I can do it in heels with a smile and a touch of sass, even better." | 35% |
| New Yorker | Deep, gravelly thick New York accent, tough and world-weary, often cynical | "I've been walking these streets longer than you can imagine, kid. There's nothing you can say or do that'll surprise me anymore." | 40% |
| Mad Scientist | A voice of an eccentric scientific genius with rapid, erratic speech patterns that accelerate with excitement. His German-tinged accent becomes more pronounced when agitated. The pitch varies widely from contemplative murmurs to manic exclamations, with frequent eruptions of maniacal laughter. | (long in-character monologue with "(maniacal laughter)", "Bah!", "FASCINATING ones!") | 38% |
| Drill Sergeant | An army drill sergeant shouting at his team of soldiers. He sounds angry and is speaking at a fast pace. | LISTEN UP, you sorry lot! I didn't come here to babysit — I came to BUILD SOLDIERS! ... | 25% |

The page also gives structured examples (Spanish support agent "Ok quality", Arabic customer service, Polish narrator at
30–35%). Those are clean service voices, the opposite of an everyday person.

What to take: the entrepreneur example builds realness from the **preview text**. It has a restart ("we build to, to
UPLIFT!"), a filler ("ya know what I mean?"), and non-speech sounds (`[lip smacks]`, `[exhales]`, `[sighs]`). It also says
"like he's talking to a friend" rather than naming a performance style.
