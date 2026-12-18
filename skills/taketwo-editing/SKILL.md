---
name: taketwo-editing
description: Edit a clear, engaging ad and inexpensive variants from existing performances using relevant footage, custom visuals, readable captions and deliberate sound. Use for assembly, polish and revisions.
---

# Make each element earn its screen time

Paths such as `scripts/taketwo` and `helpers/` are relative to the Taketwo folder:
`${CLAUDE_PLUGIN_ROOT}` when Taketwo is installed as a plugin, otherwise two folders above
this skill. Read Taketwo's main `SKILL.md` there first if it is not already loaded.

Choose the strongest performance for each beat. A compact transcript can locate
candidates; inspect the actual interval for voice, reaction, body motion and mouth
quality. Assemble a coherent spoken argument before decorating it. Cut dead space
without removing a syllable, a natural reaction or the pause that makes a payoff land.

For a reported freeze, slowdown, sync problem or failed repair, first compare the
raw take at its native timing with the preferred export and the current edit.
Locate where the defect enters before changing the footage. Use the
[repair diagnosis](references/timing-and-motion.md#diagnose-an-editing-defect);
a good source performance may only need a different edit or voice identity.

Source B-roll for the specific spoken action, object, place or proof. Use the
YouTube MCP for discovery and `helpers/fetch.py` for short downloads. Inspect the
chosen interval and portrait crop; a matching title is not enough. Browser-harness
can capture the actual product interaction. Keep sources and usable-rights notes.
An unrelated product screen weakens the claim even if the screen looks polished.
Judge clarity at the actual portrait crop and display size; enlarge a low-quality
browser thumbnail only if its detail survives. A clean factual card may explain
the beat better. Use the real requested brand lockup, not a generic money icon or
an incomplete mark; compare it with the source asset and inspect its first/final
appearance. Branding placement follows the brief, not an automatic top banner.

Choose visual treatment freely: full-frame performance, relevant inserts, an
editorial layout, a cutout, kinetic type, custom animation or a clean news package.
Explain its job in the current beat. Keep important faces and text clear, and check
the intended platform's usable area. A wipe crossing a speaking face, a blank
split-screen panel or a random color change can read as a defect.
Review moving layers together, including entrances and exits: captions can collide
with a card even when both look fine alone. Text attached to a tilted page follows
its perspective; circles, arrows and tap cues need a visible, meaningful target.

For an image-driven documentary or Vox-style explainer, use the
[Vox-style reference](../taketwo-vox-style/SKILL.md) for layered cut-outs, paper
reveals, parallax, charts and maps. It includes construction recipes and inspected
archival examples; a new generated video is not required for those techniques.

For document evidence, guided screen zooms, before/after comparisons, presenter
labels or framed footage, [Motion references](../taketwo-motion-references/SKILL.md)
indexes the full Everest Chris catalogue. Borrow the sequence that explains the beat;
use the ad's actual evidence, footage and narration timing.

For a clone, work from the [reference analysis](../taketwo-reference-analysis/SKILL.md)
and compare equivalent beats side by side. Preserve the source's pattern of visual
events, meaningful holds and focal handoffs, not just shot lengths. Check object
motion, camera motion, typography and small finish effects separately. A slow zoom
on a still is not a substitute for a transformation the reference depends on.
Invent the new content within that grammar; generic extra effects do not establish
fidelity. Verify the defining mechanisms on the actual edit before delivery.
Check their retained source intervals after trimming and retiming: a good source
move may be shortened away, reversed, slowed or replaced with a flat zoom. Exact
text can be composited onto a moving page/screen or layered over continuing footage;
readability does not inherently require a frozen scene. Keep meaningful reading
holds, and choose the method whose visible result matches the reference.

Let animations, reveals and sound cues land on meaningful words or actions. Allow
explanatory visuals time to read. Use phrase grouping and actual word timings for
captions. A graphic can add information; it must not pretend that an unspoken word
was said. Use camera movement for emphasis and continuity rather than a fixed zoom
count. Inspect neighboring skin tones and exposure before applying a shared look.
Measure face detail on generated talking heads against their start frame; light CAS
sharpening has restored soft Seedance faces ([evidence](references/timing-and-motion.md#generated-face-softness)).
Generated speech may differ from a supplied read's timing. Establish whether the
user needs the same voice identity or that exact recording/performance; those are
different constraints. Use [voice repair](../taketwo-voice/SKILL.md#repair-existing-speech)
and the [timing case](references/timing-and-motion.md#audio-led-lip-timing) before
forcing one onto the other. After a retime, compare both speaking rate and visible
motion with the selected performance.
Use whole frame counts for segments and the same clock for voice and overlays.
Check exact cut frames. Cut speech at real pauses, then listen across every seam;
ASR word edges and quiet dips inside words are not safe cut points by themselves.
Use sub-pixel transforms for smooth movement; inspect source wobble, frame-rate
conversion and grain loops. Run `motion` per segment and recheck suspicious flags
against a fixed-object patch. Track screen inserts through the shot and align taps
with the real control and finger. For construction details and prior failures,
read [timing and motion](references/timing-and-motion.md).

For new sound effects, ambience or music, use the [Openverse audio skill](../taketwo-openverse-audio/SKILL.md)
to search recorded sounds before generating them. Reuse an accepted local sound when
it fits. Choose by the scene's physical action and acoustic space, audition the
candidate, and preserve its source/license record. A library result is a candidate,
not a reason to add an effect to every cut.

Sound needs its own pass: first syllable, joins, breaths, ending, voice match,
hook/body level and music/SFX masking. Waveforms locate suspicious boundaries;
transcription locates words; neither judges pronunciation or emotion. The local
compositor performs measured two-pass mastering and measures the final mix.
Check speech under the loudest effects, especially at the payoff word and the
last word before a loud cut. Retiming,
gain, EQ or ducking can preserve the impact while keeping the line intelligible;
integrated loudness and a correct transcript alone cannot establish that balance.
Account for audio embedded in generated clips and B-roll as well as added music
and SFX. Mute or rebalance an unwanted source bed without erasing useful speech or
ambience. Use the existing review helper's aligned audio evidence and short named
sections around dense sound cues; whole-ad averages can hide a masked phrase.
`review --edl` also writes `audio-balance.json` (video-use's section rule: an effect louder than
the speech next to it, an end card 15 dB under the dialogue, music-only louder than dialogue
are bugs); pass `--audio-evidence` so effects and speech are measured on compose's own stems.
Ramp music out before an end card or stinger with `audio.music.until` (its start) rather
than letting the tail decay under the CTA, unless the reference deliberately keeps a bed.
Treat audio events as beats: a laugh, gasp or applause after a line belongs to it; keep
the reaction, and never cut inside one (`cutpoints plan` extends past them, `seams` flags them).
Repeated effects can be tiring even below the voice: vary or remove them according
to the scene. Check the final mixed phrase, not only the replacement voice file.

`helpers/compose.py` supports cuts, layers, captions, supers, images, chroma,
camera motion, sound and end cards. Its docstring is the EDL reference. For custom
drawers, set `custom_module` to a project-local Python file and name its function
on the overlay. Declare external `cache_dependencies` to make reuse correct.
Python/ffmpeg or another appropriate installed tool can build sequences outside
this compositor; the delivery and review requirements remain the same.

Reuse the approved body for compatible hook variants; check the new transition.
Caption and graphics revisions should reuse audio; audio revisions should reuse
picture. The content cache does this for compositor stages. Preserve source clips
and earlier cuts so a failed refinement does not destroy an accepted result.

Inspect the delivered export at the opening, cuts, changing overlays, hands/mouths
and ending. `helpers/review.py` gathers frames, waveform windows and measurements;
it does not grade taste. Fix timecoded defects and inspect the revised output.
Challenge the edit as well as its execution: would removing a transition, insert,
repeated graphic or sound make the meaning clearer without losing a useful beat?
Check suspect moments with and without it; a successfully rendered effect may still
be unnecessary. Judge the sequence in context, including what immediately follows.
For a reference clone, the creative review needs the original user request,
reference video and actual candidate, not only the editor's plan or a defect list.
Compare the defining techniques and then look for important differences the plan
missed. Ask for the largest timecoded mismatch and its practical correction, not
just a score. An explicitly requested move or performance that is still absent
cannot pass because the layout and claims are correct. A specialized claims or
technical review may stay narrow, but it cannot serve as the creative review.
Scope each verdict to what was inspected; frames and loudness measurements cannot
pass an unheard mix as intelligible.
Distinguish technical checks, playback, listening and user approval in the handoff.

**Critic before the user sees it (required for anything published: ad, promo, launch).**
Spawn one separate critic sub-agent with the [critic brief](references/critic.md): the
user's requests verbatim, the reference, the script, the export, the EDL and the review
evidence. It roasts, not praises: a verdict, ranked timecoded problems with evidence,
and the five fixes to do first. Fix, re-render, re-review; at most three rounds, then
hand the remaining problems to the user instead of looping. The critic cannot hear
either; its audio findings rest on transcripts, `audio-balance.json` and `audio_view`.
