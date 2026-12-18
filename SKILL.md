---
name: taketwo
description: Make polished 9:16 AI video ads and reusable variants from a brief or reference ad, such as UGC, talking-head, product and explainer ads for TikTok, Reels, Shorts and Meta, with AI video generation, ElevenLabs voices and FFmpeg editing under the coding agent's creative direction. Use when the user chooses Taketwo.
metadata:
  openclaw:
    homepage: https://github.com/PaperBoardOfficial/taketwo
    requires:
      bins:
        - python3
        - ffmpeg
        - ffprobe
    envVars:
      - name: KIE_API_KEY
        required: false
        description: Kie.ai key for image, video and lip-sync generation
      - name: ELEVENLABS_API_KEY
        required: false
        description: ElevenLabs key for voices, speech, sound effects, music and Scribe
      - name: WHISPER_API_KEY
        required: false
        description: OpenAI key for Whisper transcription
      - name: OPENAI_API_KEY
        required: false
        description: Legacy fallback for WHISPER_API_KEY
      - name: SCRAPECREATORS_API_KEY
        required: false
        description: ScrapeCreators key for Meta Ad Library downloads
      - name: UPLOAD_SUPABASE_URL
        required: false
        description: Supabase project URL for uploading reference files to providers
      - name: UPLOAD_SUPABASE_KEY
        required: false
        description: Supabase key for those uploads
      - name: UPLOAD_BUCKET
        required: false
        description: Supabase Storage bucket for those uploads
      - name: YT_COOKIES_FILE
        required: false
        description: Optional cookies file for YouTube downloads
      - name: EMOJI_DIR
        required: false
        description: Optional folder of emoji PNGs for stickers
---

# Taketwo

You direct the ad. Understand the viewer, write a coherent script, choose a visual
idea, source or generate the performances, edit, inspect, and improve the result.
Choose the tools and treatment that serve the brief. The helper catalog supplies
capabilities; it does not select a style or enforce a production template.

Taketwo's folder is `${CLAUDE_SKILL_DIR}`: the folder that holds this SKILL.md
(an agent that leaves that placeholder unexpanded uses this file's folder). Every
`scripts/taketwo` command in these skills means `"${CLAUDE_SKILL_DIR}/scripts/taketwo"`, run
from the user's working folder, where `projects/` lives. Do not write into the
Taketwo folder when it is an installed copy. Provider keys come from the environment,
a `.env` in the Taketwo folder, or `~/.taketwo/.env`.

Resume the project's `brief.md` and `project.md`. For new work,
`scripts/taketwo new <slug>` creates those files and a zero-spend `budget.json`.
Write assets and output under `projects/<slug>/`; create folders when they gain a
file. Keep one current direction and selected script. Record relevant sources,
accepted assets, decisions and the next action so another agent can continue.
On resuming or revising, read the project's unresolved user feedback. Carry each
reported defect into a check on the changed output; a successful repair command
does not close it. Apply later choices to affected speech, graphics and variants.
For an editing defect, compare the affected raw take with its own audio, the
user-preferred export and the current edit before choosing a repair. A rejected
repair reopens the diagnosis; follow the editing skill's
[source comparison](skills/taketwo-editing/references/timing-and-motion.md#diagnose-an-editing-defect)
before adding another treatment or replacing an accepted performance.

**Spoken production: hear the performance before buying the batch.** Read the
[voice skill](skills/taketwo-voice/SKILL.md) before the first request for new or
changed speech, including native video-model speech, conversions and authorized
clones. Direct emphasis, phrasing and the opening; listen to a representative read
and inspect one speaking pilot before expanding video production. Audio-first work
starts with the directed read; native speech starts with one short video audition.
Record the exact reviewed asset, direction and timecoded listening findings. An
accepted voice identity, prompt, transcript or waveform is not a performance check.
If nobody can listen, obtain a listening review before batching, unless the user
chose to judge speech on the finished video instead: record their words with
`provider waive-listening` and submit with `--speech waived`. Direction and your own
transcript and frame checks still apply, and the finished video is their first
listen. Honour requested user sign-off and reuse accepted work; this is not a new
approval step for every line. New provider submissions declare `--speech none|pilot|reviewed`; production
speech uses a [listening record](skills/taketwo-voice/references/performance-review.md).

## Read what changes a decision

| Need | Skill |
|---|---|
| Understand and closely match a supplied ad | [Reference analysis](skills/taketwo-reference-analysis/SKILL.md) |
| Research customer language and demand; develop coherent scripts, hooks and CTAs | [Writing](skills/taketwo-writing/SKILL.md) |
| Cast, stage and generate live action or animation with the right inputs | [Production](skills/taketwo-production/SKILL.md) |
| Cast believable voices that fit the character, direct delivery, supply audio references or repair speech | [Voice](skills/taketwo-voice/SKILL.md) |
| Relevant B-roll, deliberate editing and useful variants | [Editing](skills/taketwo-editing/SKILL.md) |
| Find recorded sound effects, ambience and music through a free, no-key API | [Openverse audio](skills/taketwo-openverse-audio/SKILL.md) |
| Vox-style documentary motion from stills: cut-outs, paper reveals, charts and maps | [Vox-style editing](skills/taketwo-vox-style/SKILL.md) |
| Camera moves, graphic effects and editorial sequences such as document highlights or screen zooms | [Motion and cinematography references](skills/taketwo-motion-references/SKILL.md) |
| Natural performance, product handling, timed actions and physically motivated camera behavior | [Abdul Shakoor examples](skills/taketwo-abdul-shakoor-references/SKILL.md) |
| Shared staging, character animation, sheets, storyboards and drawn motion paths | [Filmera examples](skills/taketwo-filmera-references/SKILL.md) |

Start with the relevant skill, then open the particular example or helper that
helps. Choose among the reference collections by the uncertainty: **Motion** for
effect mechanics and composed editorial sequences, **Abdul** for performance and physical cause, **Filmera**
for staging, continuity and reference construction. These are complementary:
an orbit around a conversation may need Motion's geometry and Filmera's eyelines;
a thrown-camera handoff starts with Abdul's physical example. Open another
collection only when it answers a remaining question; reading all three is not
a required sequence. The collections supply examples, not competing production
workflows. Motion includes local English prompts/code and separately labelled
Melies use-case, direction and inspection summaries with source links; the voice skill links selected
ElevenLabs examples; Vox-style editing distills the local image-based documentary
experiments. Source prompts, bindings and limitations sit behind short
entrypoints. They do not override the user's reference, current provider
documentation or recorded results.
You may invent a better approach; no requirement to use every source or sheet.

For close cloning, or a new or previously failed directing problem, start with the
[technique-to-example guide](skills/taketwo-reference-analysis/references/directing-examples.md)
before designing the shot. It routes by the behavior needed, including animated
acting, spatial camera travel, scene transformations and conversation geometry.
Open the selected original prompt and its input roles; a catalog title alone is
not a reference study. In the existing shot notes, say what mechanism you borrowed,
where you implement it and how you will check it. If no example fits, say so and
design a focused test; do not force the closest-looking story onto the brief.
Reuse a previously demonstrated method when it fits the current requirement;
confidence in a generic prompt is not demonstrated performance.

For a close clone, use reference analysis before committing to a style or paid batch.
Carry its defining mechanisms and source intervals into production and edit checks;
technical correctness and a similar palette alone do not establish a match.
Explicitly requested camera moves or other defining creative features are delivery
requirements. Before expanding a paid batch, record the representative output that
demonstrates them, or the focused test still needed. Technical or claims approval
cannot waive a missing creative requirement. Test autonomously within authorization;
this is not another mandatory user-approval step.

## Requirements

- Deliver mobile 9:16, normally 720x1280 H.264/yuv420p with AAC 48 kHz. Generate video
  and export at or below 720p. Working stills must also fit the 720/1280 bounds. If
  an image model's smallest supported tier is 1K, use it only as a temporary native
  intermediate, then cleanly downsample before upload or editing. Do not choose
  2K/4K or degrade the image. Preserve reference-sheet proportions and all panels.
  Use 30 fps delivery unless the current brief says otherwise; inspect motion when
  sources have another frame rate.
- Keep claims, demonstrations and product UI grounded in actual evidence. Captions
  represent what is heard. An exact transcript does not prove correct pronunciation.
- Preserve accepted faces, performances and source files. Change the requested
  part; keep earlier cuts. Reference matching includes body, eyes, voice and pacing.
- Spend within the user's existing authorization. Record it in `budget.json`;
  currencies are separate, zero means no spend and explicit `null` means uncapped.
  Kie/Higgsfield submissions retain a local receipt. Recover uncertain jobs by ID before
  considering another paid attempt. A past project's budget is not a new budget.
- Inspect the actual export. Separate frame inspection, playback, listening, user
  acceptance and campaign results. Report unresolved defects and inspection limits.
  A render finishing or a model praising itself is not quality evidence.

Make the first three seconds purposeful, and make the body deliver their promise.
Test an uncertain performance or interaction in a short clip before buying a full
sequence. Keep script meaning intact when tightening: remove a secondary point
before compressing the remaining explanation into shorthand.

For realistic human presenters, start from an inspected photographic reference.
Use a suitable supplied photo or source candidates with ScrapeCreators MCP Pinterest
search via the [prepare/call/import workflow](tools.md#pinterest-person-references).
Before using a sourced person, follow the production skill's query and
individual-image review guidance; downloading candidates does not approve them.

Edit with clear intent. Inspect the opening, important reactions, inserted proof,
cuts, captions and ending; repair the highest-impact defect and check the changed
export. Reuse the approved body for compatible hook variants and reuse footage for
caption, graphics and editing variants. Inspect their joins and changed layers.

Use [the tool map](tools.md) for runnable commands. Browser-harness and configured
ScrapeCreators/YouTube MCP tools support research and sourcing; Python and ffmpeg
remain available for custom editing. Store useful feedback through [learning.md](learning.md), with its
scope and evidence. Keep one current recommendation instead of accumulating
contradictory rules.
