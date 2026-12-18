---
name: taketwo-openverse-audio
description: Find and download recorded sound effects, ambience and music with Openverse's free, no-key API. Use when a Taketwo edit needs sounds such as rain, room tone, footsteps, impacts or a music bed; shortlist, audition and retain source licenses before mixing.
---

# Openverse audio

Paths such as `scripts/taketwo` and `helpers/` are relative to the Taketwo folder:
`${CLAUDE_PLUGIN_ROOT}` when Taketwo is installed as a plugin, otherwise two folders above
this skill. Read Taketwo's main `SKILL.md` there first if it is not already loaded.

Find sounds that make the picture feel physical and support its meaning. Reuse a
fitting accepted local asset first. For new library sounds, search Openverse before
generating audio or browsing arbitrary downloads. Use another source or generation
when the search cannot supply the sound the scene needs.

Read [API recipes](references/api.md) when searching or downloading. Use the public
API and Taketwo's existing `fetch url` helper; no extra provider, key or MCP is needed.
For performed dialogue, use [Voice](../taketwo-voice/SKILL.md).

## Find and select

1. Name the sound's job and perspective: rain heard through a window, a close paper
   fold, a distant crowd, a soft cue at a reveal. Search the physical source and
   material before adjectives such as “epic.” Try a few distinct queries when
   needed; don't download a catalogue.
2. Start with `license=cc0`. If the right sound is unavailable, consider `by` with
   attribution that can actually accompany publication. Categories are optional:
   if `sound_effect` gives few results, remove it. Many real recordings have no
   category. Music searches may benefit from `category=music`.
3. Shortlist a few candidates using duration, tags and source descriptions. Inspect
   the original source page for the license and recording context. API metadata
   does not establish rights or sound quality. Free API access does not make every
   recording unrestricted; exclude NC material from commercial ads, and do not
   assume ND/SA material fits the intended edit/distribution. Prefer a compatible
   alternative when its conditions cannot be met.
4. Download selected candidates, inspect the actual file, and audition the section
   intended for use. Check noise, distortion, abrupt edges, unwanted speech/music,
   and whether perspective and room sound fit. A rain recording might contain
   thunder or birds. Waveforms and tags cannot establish what it sounds like. If
   listening is unavailable, label it unlistened instead of approving it.
5. Keep the source/license record beside the selected file. Retain required credits
   in the delivery's attribution file and specify where they accompany publication.
   Don't mark a blocked or unchecked source page as verified.

Useful query changes, not a fixed sound palette:

| Scene need | Try |
|---|---|
| Rain ambience | `rain window`, `rain roof`, `light rain`, then broader `rain` |
| A physical reveal | `paper rustle`, `card slide`, `small metal latch` |
| A believable room | `cafe ambience`, `office room tone`, `quiet street` |
| A gentle transition | `soft whoosh`, `cloth swish`, `short click` |
| A dialogue-friendly bed | `instrumental ambient`, `minimal percussion` |

## Use it in the edit

Let the visual cause motivate the cue. Place a latch click at contact, a sweep
during travel, and a reveal accent at the reveal. Keep ambience continuous where
the scene is continuous; trim and crossfade loops deliberately. Vary or remove
repeated accents. Silence can be the better choice.

Follow [Editing](../taketwo-editing/SKILL.md) for mixing and final review. Check the
actual mixed phrase under the strongest effects, especially its first consonant
and payoff word; adjust timing, gain, fades or ducking when they hide speech.
Listening to a clean narration stem or measuring whole-ad loudness cannot approve
the mix. Record the used excerpt and any edits with the asset's source details.
