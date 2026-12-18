# Preserve the selected speech

Use this when multiple shots, variants or revisions could cause wording to drift.
Write the coherent script first. This tool protects text integrity; it cannot
approve facts, naturalness or pronunciation.

```json
{
  "revision": "s01",
  "segments": {
    "hook": {"units": ["Check", "@{brand!}", {"display":"BrightLedger","spoken":"Bright Ledger"}, "today."]},
    "body": {"units": ["See whether you qualify."]}
  }
}
```

Save inside the project as `source/script.json`. Plain strings are exact spoken
words. Display/spoken pairs allow deliberate, equivalent spellings or numbers.
They are indivisible caption units; pair a phrase only when needed. `@{name}`
marks a word and `||` marks a caption break. Markers do not reach the provider.

A prompt template contains `{{speech}}` once:

```text
Preserve the supplied character and room. She says exactly: "{{speech}}"
Use the selected performance direction. Keep the closing reaction.
```

```bash
scripts/taketwo run script project projects/AD/source/script.json --segment hook
scripts/taketwo run script bind projects/AD/source/script.json --segment hook --template projects/AD/prompt.txt --out projects/AD/bound.json
```

Place the resulting JSON object in the provider request's prompt field. The generic
provider helper verifies its segment hash and template before sending a string.
Changing that segment requires rebinding it; unchanged body bindings still work.
Moving a project also requires rebinding because the source path is absolute.
Plain-text requests remain supported. Bindings are not approval records.

After generation, independently transcribe the actual audio. Resolve its words:

```bash
scripts/taketwo run moments projects/AD/source/script.json projects/AD/actual-words.json --segment hook --words-out projects/AD/captions.json
```

Never fill missing spoken words from the authored script. Inferred substitutions
remain flagged until a recorded listening correction covers the actual occurrence.
Keep separate factual supers distinct from captions. For an external TTS tool use
the projected speech and inspect its output separately: TTS does not automatically
consume this binding object.
