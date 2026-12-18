# Taketwo: Open-Source AI Video Ad Generator for Claude Code and Codex

**Taketwo turns Claude Code or OpenAI Codex into an AI video ad studio.** Give your
coding agent a brief or a reference ad and it writes the script, casts and directs
AI presenters, generates shots with models such as Seedance and Kling, records
ElevenLabs voices, edits with FFmpeg, adds captions, music and sound effects, and
exports finished **9:16 vertical video ads** for TikTok, Instagram Reels, YouTube
Shorts and Facebook or Meta ads.

It is a set of **agent skills** plus tested **Python and FFmpeg tools**: no web app,
no SaaS account and no locked templates. The agent makes the creative decisions; the
tools handle provider requests, timing, budgets, caching and review evidence.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-8A63D2.svg)](SKILL.md)
[![Codex](https://img.shields.io/badge/OpenAI%20Codex-AGENTS.md-111111.svg)](AGENTS.md)

**Use it for:** AI UGC ads, talking-head presenter ads, product demo videos,
testimonial-style ads, explainer and news-style shorts, Vox-style documentary
explainers, reference ad remakes and hook variants for A/B testing.

## Contents

- [Why Taketwo](#why-taketwo)
- [Features](#features)
- [Quick start](#quick-start)
- [Install as a Claude Code plugin](#install-as-a-claude-code-plugin)
- [Install as a Claude Code skill](#install-as-a-claude-code-skill)
- [What Taketwo runs, sends and stores](#what-taketwo-runs-sends-and-stores)
- [How it works](#how-it-works)
- [Supported models and providers](#supported-models-and-providers)
- [Included agent skills](#included-agent-skills)
- [Example prompts](#example-prompts)
- [FAQ](#faq)
- [Contributing, license and credits](#contributing-license-and-credits)

## Why Taketwo

Most AI video ad generators are template SaaS tools: pick an avatar, paste a script,
get a generic clip. Taketwo takes the opposite approach. Your coding agent acts as
the director and editor, and Taketwo gives it the craft knowledge and the tools a
real production needs.

- **Agent-directed, not template-driven.** Claude Code or Codex chooses the angle,
  script, staging, shots and edit for each brief. Helpers enforce facts such as
  timing, budget and output size; they never pick a style for you.
- **Reference matching.** Hand it a winning ad. It studies the video frame by frame
  (framing, performance, pacing, transitions, sound) and rebuilds it for your product.
- **Believable people and voices.** Guidance for realistic AI presenters, eyelines,
  multi-person scenes, original ElevenLabs Voice Design voices and listening checks
  before paying for a batch.
- **Spend control.** Every paid call is reserved against a per-project budget,
  saved as an exact request with a receipt, and recoverable without blind
  resubmission. A new project starts at zero spend.
- **Model agnostic.** Send exact requests to any image or video model on
  [Kie.ai](https://kie.ai) or [Higgsfield](https://higgsfield.ai). No hidden model
  aliases or silent fallbacks.

## Features

**Script and strategy**
- Audience research, hooks, angles, CTAs and first-three-seconds planning for ads.
- One authoritative script with spoken and display forms for brand names and numbers.
- Hook variants around a shared body for creative testing.

**Reference analysis and sourcing**
- Timestamped contact sheets, native-cadence transition inspection and sequence maps.
- Meta Ad Library downloads, Pinterest reference photos, YouTube search and clip
  download, Wikimedia images and Openverse sound effects and music.

**AI generation**
- Exact JSON requests to Kie.ai and Higgsfield for image, video, lip-sync and repair
  models, with dry runs, receipts, polling and job recovery.
- Presenter images, character and location sheets, storyboards and drawn camera paths.
- ElevenLabs text to speech with word timings, Voice Design, speech to speech,
  voice isolation, forced alignment, sound effects and music.

**Editing and finishing (local, FFmpeg)**
- Layered compositing, cuts, captions, graphics, camera motion and chroma keying.
- Word-timed events: tie a graphic or cut to the exact spoken word.
- Whisper or ElevenLabs Scribe transcription, transcript-versus-script checks.
- Two-pass loudness mastering, music ducking and content-based render caching.

**Review and quality checks**
- Final-file frame sheets, boundary excerpts and audio evidence.
- Voice diagnostics: pitch, range, pacing, spectrograms and take comparisons.
- Motion shudder detection and timecoded defect tracking across revisions.

Output is a vertical 9:16 video at up to 720x1280.

## Quick start

Requirements: Python 3.10+, `ffmpeg` and `ffprobe`, and a coding agent
([Claude Code](https://claude.com/claude-code) or [Codex](https://openai.com/codex)).

```bash
git clone https://github.com/PaperBoardOfficial/taketwo.git
cd taketwo
uv sync --all-extras       # or: python3 -m venv .venv && .venv/bin/pip install requests numpy pillow pytest yt-dlp
cp .env.example .env       # add only the provider keys you plan to use
scripts/taketwo doctor     # checks local tools and configuration, no network calls
scripts/taketwo new my-ad  # creates projects/my-ad with brief.md, project.md, budget.json
```

Then open the folder in your coding agent and describe the ad:

> Use Taketwo to make a 20-second UGC ad for my skincare serum. Match the pacing of
> this reference: [link]. Make two hook variants. Budget: 15 USD.

Editing and analysis need no API keys. Generation uses the keys in `.env`
(`KIE_API_KEY`, `ELEVENLABS_API_KEY`, `WHISPER_API_KEY` and others listed in
[.env.example](.env.example)). Higgsfield uses its own sign-in:
`scripts/taketwo run provider hf login`.

## Install as a Claude Code plugin

The repository is a Claude Code plugin and its own one-plugin marketplace:

```
/plugin install taketwo --marketplace PaperBoardOfficial/taketwo
```

On Claude Code versions before 2.1.275, run `/plugin marketplace add PaperBoardOfficial/taketwo`
and then `/plugin install taketwo@taketwo`. The plugin needs `ffmpeg`, `ffprobe`,
Python 3.10+ and [uv](https://docs.astral.sh/uv/) on your machine (without uv, install
`requests`, `numpy`, `pillow` and `opencv-python-headless` into your `python3`).
`yt-dlp` is optional, for downloading reference videos. Put provider keys in
`~/.taketwo/.env` or export them in your shell.

Projects are created in the folder you open Claude Code in, never inside the plugin;
set `TAKETWO_WORKSPACE` to choose another folder and `TAKETWO_HOME` to move
`~/.taketwo`. If you use Claude Code's Bash sandbox, the first run also needs write
access to `~/.taketwo` and uv's cache folder.

## Install as a Claude Code skill

The repository root is also a plain skill named `taketwo`. Link it into your personal
skills folder so every Claude Code session can use it:

```bash
ln -s "$PWD" ~/.claude/skills/taketwo
```

Or install a copy with the [skills CLI](https://skills.sh), which works for Claude
Code, Codex and other agents:

```bash
npx skills add PaperBoardOfficial/taketwo
```

Restart any open session so it picks up the new skill. Codex reads
[AGENTS.md](AGENTS.md) in this folder, which points it to [SKILL.md](SKILL.md).
A copied install has the same requirements as the plugin. Check it by running
`/path/to/the/copy/scripts/taketwo doctor` from your own project folder, and keep keys in
`~/.taketwo/.env`.

## What Taketwo runs, sends and stores

- **Runs** local Python helpers, `ffmpeg` and `ffprobe`. When the plugin or a copied
  install has no `.venv`, `scripts/taketwo` uses `uv` to install the exact packages in
  [uv.lock](uv.lock) from PyPI into `~/.taketwo/venv` on first use.
- **Sends** requests only to the providers your agent chooses for a step, with that
  provider's own key: Kie.ai (`api.kie.ai`), ElevenLabs (`api.elevenlabs.io`), OpenAI
  Whisper (`api.openai.com`), ScrapeCreators (`api.scrapecreators.com`), Higgsfield
  (`mcp.higgsfield.ai`) and, for public file links, your own Supabase Storage bucket.
  Prompts, scripts and the media a step needs (for example a reference frame or a
  voice line) go to that provider. Generation, voice and transcription helpers check
  the project's `budget.json`, which starts at zero, before a paid call and log
  estimated spend in `spend.jsonl`. Not budget-checked: ElevenLabs sound effects and
  music (logged after the call), saving a designed ElevenLabs voice, and ScrapeCreators
  Meta ad lookups (not logged).
- **Fetches** generated media from the providers; free music and images from Openverse
  and Wikimedia Commons; Meta Ad Library videos and Pinterest image results for ads you
  study; and YouTube or other videos with `yt-dlp`, from links you give it or YouTube
  searches the agent runs. When `YT_COOKIES_FILE` is set or `~/.yt-cookies.txt` exists,
  `yt-dlp` sends those cookies to YouTube.
- **Reads credentials** from your environment, a `.env` in the Taketwo folder, or
  `~/.taketwo/.env`. The Higgsfield sign-in token is stored in `~/.taketwo/higgsfield.json`.
  Nothing is sent anywhere else: there is no telemetry and no Taketwo server.
- **Writes** projects, including renders, render caches and transcripts, under
  `projects/` in your working folder. The Python environment, the optional `.env` and
  the Higgsfield token live in `~/.taketwo`; uv keeps its download cache in its own
  cache folder.

## How it works

1. **Brief.** `scripts/taketwo new SLUG` creates a project with the brief, a running
   project log and a budget. Zero means no paid calls.
2. **Research and script.** The agent studies the audience and any reference ad,
   then writes one coherent spoken script.
3. **Pre-production.** It sources or generates presenter photos, locations and
   products, and assigns each input a clear role.
4. **Voice first.** It directs and listens to the speech before buying video.
5. **Generate.** It sends exact provider requests, tests one representative shot,
   then expands.
6. **Edit.** Local tools cut, layer, caption, mix and master the ad.
7. **Review and iterate.** It inspects the actual export, tracks every defect by
   timecode and produces variants.

See [SKILL.md](SKILL.md) for the agent's full instructions and [tools.md](tools.md)
for every helper command.

## Supported models and providers

| Area | Providers and tools |
|---|---|
| Video and image generation | Any model on [Kie.ai](https://kie.ai) or [Higgsfield](https://higgsfield.ai), for example Seedance, Kling and GPT Image |
| Voice, music and sound effects | [ElevenLabs](https://elevenlabs.io): TTS, Voice Design, speech to speech, SFX, music |
| Transcription | OpenAI Whisper, ElevenLabs Scribe |
| Reference sourcing | ScrapeCreators (Meta Ad Library, Pinterest via MCP), YouTube via `yt-dlp`, Wikimedia, Openverse |
| Editing and rendering | FFmpeg, ffprobe, Pillow and NumPy, all local |
| Asset upload for providers | Supabase Storage (optional) |

## Included agent skills

| Skill | Purpose |
|---|---|
| [taketwo](SKILL.md) | Main entrypoint: production workflow from brief to export |
| [taketwo-writing](skills/taketwo-writing/SKILL.md) | Ad scripts, hooks, angles and CTAs |
| [taketwo-reference-analysis](skills/taketwo-reference-analysis/SKILL.md) | Decode and remake a reference ad |
| [taketwo-production](skills/taketwo-production/SKILL.md) | Realistic presenters, staging, shots and provider requests |
| [taketwo-voice](skills/taketwo-voice/SKILL.md) | Voice casting, direction, ElevenLabs and speech repair |
| [taketwo-editing](skills/taketwo-editing/SKILL.md) | Cuts, captions, sound, motion and delivery |
| [taketwo-vox-style](skills/taketwo-vox-style/SKILL.md) | Vox-style documentary explainers from still images |
| [taketwo-motion-references](skills/taketwo-motion-references/SKILL.md) | Camera moves, graphic effects and editorial sequences |
| [taketwo-abdul-shakoor-references](skills/taketwo-abdul-shakoor-references/SKILL.md) | Directing examples for realistic people and camera behavior |
| [taketwo-filmera-references](skills/taketwo-filmera-references/SKILL.md) | Staging, continuity and character animation examples |
| [taketwo-openverse-audio](skills/taketwo-openverse-audio/SKILL.md) | Free sound effects, ambience and music with license records |

## Example prompts

- "Make a 15-second AI UGC ad for this app. A woman in her 30s films herself in her
  car and reacts to finding money she was owed. Two hooks."
- "Remake this competitor's TikTok ad for our product. Keep its pacing and
  transitions, change the presenter and script."
- "Turn this blog post into a Vox-style 30-second explainer using still images,
  maps and a chart."
- "The voice in v3 sounds robotic at 0:04. Fix only that line and keep the picture."

## FAQ

**Is Taketwo free?** Yes. Taketwo is MIT licensed. You pay only the providers you
choose to call, and every paid call is checked against the project budget first.

**Which AI video models does it support?** Any image or video model exposed by
Kie.ai or Higgsfield, including Seedance and Kling. The agent writes the exact model
ID and fields from the provider's current documentation.

**Do I need Claude Code?** You need a coding agent that can read files and run
commands. Taketwo is designed for Claude Code and Codex.

**Can it make UGC ads and talking-head ads?** Yes. Realistic presenters, natural
speech, multi-person conversations and handheld phone-camera styles are core
use cases.

**Does it publish or run ads?** No. Taketwo produces the video files. Upload them to
TikTok, Meta, YouTube or any ad platform yourself.

**What resolution does it export?** Vertical 9:16 at up to 720x1280.

## Project layout

```
SKILL.md            main agent skill
AGENTS.md           entrypoint for Codex and other agents
tools.md            helper command reference
scripts/taketwo     CLI: new, doctor, skill, run HELPER
.claude-plugin/     Claude Code plugin and marketplace manifests
helpers/            Python tools: provider, voice, transcribe, compose, review, ...
skills/             focused skills and reference libraries
tests/              local tests with synthetic media (no paid calls)
projects/           your ads (git-ignored)
```

## Testing

```bash
.venv/bin/python -m pytest -q
```

The tests use synthetic media and mocked providers, so they spend no credits. They
check engineering behavior (timelines, caching, budgets, transcripts, requests), not
creative quality.

## Contributing, license and credits

Issues and pull requests are welcome. Keep creative judgment in the agent and keep
changes narrow; see [AGENTS.md](AGENTS.md) and [learning.md](learning.md).

Taketwo is released under the [MIT License](LICENSE). Reference skills quote public
prompts and examples from their original authors; see [THIRD-PARTY.md](THIRD-PARTY.md)
for sources and removal requests.
