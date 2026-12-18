# Voice Design prompt references

Collected 2026-10-15 for designing original ElevenLabs voices that sound like real, untrained people. **Stock and Voice
Library voices are not allowed (see the voice skill).** These are external examples and practitioner claims, not verified
recipes. Audition every design and give the user the files.

Start with [the strategy](strategy.md) (rules, preview-text craft, parameters, template). Open a source only when its
mechanism is what you need.

| Need | Source | Kind |
|---|---|---|
| Official format, quality ladder, FX-word warning, guidance values, everyday examples with imperfect preview text | [ElevenLabs guide](prompts/elevenlabs-official-examples.md) | Official docs, verbatim |
| "Not a radio announcer, just a regular bloke": situation plus negation prompts | [GitHub: Perth pint prices](prompts/github-community-prompts.md#1-regular-guy-voices-written-as-negations-iamjohnnymacperthpintprices) | Working project |
| Field order, "not X, not Y", accent intensity, pace comes from sample text | [GitHub: voice-forge](prompts/github-community-prompts.md#2-ordered-engineering-block-then-persona-infiquetravoice-forge) | Tested guide |
| Accent through phonetics, dialect-spelled preview, guidance 40, feedback to rewrite, minors blocked | [GitHub: corosolto](prompts/github-community-prompts.md#3-regional-accent-through-mechanics-dialect-spelling-and-high-guidance-corosoltoclient) | Iteration log |
| LLM brief that writes descriptions from a character dossier | [GitHub: ElevenLabs X to Voice](prompts/github-community-prompts.md#4-elevenlabs-own-description-generator-elevenlabsexamples-x-to-voice-removed-2026-03-31) | Official example (removed) |
| Why voices sound alike and polished, v4 homogenization, tags that overact, whisper cap, interruptions | [Reddit and X, Sep–Oct 2026](prompts/community-reddit-x-2026-10.md) | Practitioner reports |
| What our user rejected and accepted, with measurements | [Pool-ad Goggles](prompts/taketwo-pool-ad-goggles.md) | Local evidence |

Sources, dates and limits are listed in [manifest.json](manifest.json).
