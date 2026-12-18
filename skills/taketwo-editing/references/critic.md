# Critic brief

Adopted from browser-use/video-use's self-eval critic (read 2026-10-15) and taketwo's creative review rules. Spawn one
separate sub-agent for anything the user will publish (ad, promo, launch), after the technical review and before the user
sees the cut. Fresh eyes catch what the author stopped seeing: a cut-off payoff line, a half-second meme, an unreadable
caption, a requested move that never made it in.

## Give the critic

- The user's requests for this piece, **verbatim**, including later corrections, rules (e.g. "never use stock voices") and
  verdicts on earlier versions.
- The reference video and its sequence map, when the piece is a clone.
- For a repair, the affected raw take with its own audio/native timing, the user's
  preferred export, and the rejected attempt, with their actual edit provenance.
- The script and the claims/facts file.
- The export, the EDL, `review` output (frames, windows, `audio-report.json`, `audio-balance.json`) and, for voices,
  `audio_view` views/profiles. Do not give it the editor's opinion of the cut.

## Brief (paste and fill)

> You are the critic for a short ad before the client sees it. Roast it; do not praise it. You have: the client's requests
> verbatim [...], the reference [...], the script [...], the export [...], the EDL [...], review evidence [...].
> 1. Verdict in one line: would you ship this? Name the single largest problem.
> 2. Ranked problems, most damaging first. For each one give the timecode, what is wrong, the evidence (a frame path, a level
>    from audio-balance.json, a transcript line, a quote of the request it breaks) and the practical fix.
> 3. The five fixes to do first, in order.
> 4. Requests or reference mechanisms that are missing or only partly met: each is a failure, however good the rest looks.
> 5. What you could not check. You cannot hear: say which audio judgments rest on transcripts or measurements only.
> No scores out of ten. No generic advice. Every point needs a timecode and evidence.

## Use the result

Fix the ranked problems in order, re-render, re-run `review`, and re-brief the critic with the new export: at most three
rounds. Then hand the user the export together with the remaining problems, rather than looping or hiding them. Record the
critic's verdicts and what changed in the project notes.

Scope the verdict to what was inspected. Frame counts, word alignment and a player
reporting no dropped frames cannot close a complaint about how motion or speech
feels. If playback or listening was unavailable, identify the remaining review and
label the deliverable accordingly; do not report that modality as verified.
