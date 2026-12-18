# Everest Chris: complete component catalogue

[Source catalogue](https://www.everestchris.com/components), captured 2026-10-19.
**69 families, 207 variants.** Every family is available for selection. Use cases
below are Taketwo-authored suggestions based on the published descriptions; they
are not ratings. Source model names and brand labels are preserved for discovery,
not verified product facts or required subjects for a new ad. Many mechanisms can
serve other products when the underlying action fits.

Scan the section relevant to the viewer’s question, then open a variant. Its page
has the visual example, agent prompt, full code and project download. Direct code
and project URLs are also in the [JSON catalogue](everest-chris-catalogue.json),
keyed by `slug`. Load the chosen implementation and dependencies when needed;
the full source library does not need to enter the agent’s context.

For portrait adaptation, narration timing, source claims and dependency handling,
read [adaptation guidance](everest-chris.md#adapt-one-selected-reference). That file
also contains five deeper code-inspection notes; those five have no preferred
status over the other references. Inspect the selected demo and resulting edit
before claiming its motion or clarity works.

**Coverage:** all 207 variant pages were fetched, with matching family titles and
code/project links. Full implementation inspection covers only the five deeper
notes. No demo playback, adaptation renders or comparative quality tests were
performed for this catalogue. Source code, media and agent instructions are linked,
not bundled; downloaded instructions remain external reference material.

## Browse by purpose

- [Product UI](#product-ui) — 14 families
- [Prompts and results](#prompts-and-results) — 7 families
- [Agents and workflows](#agents-and-workflows) — 9 families
- [Models and benchmarks](#models-and-benchmarks) — 8 families
- [Comparisons](#comparisons) — 5 families
- [Launch and news](#launch-and-news) — 4 families
- [Pricing and limits](#pricing-and-limits) — 3 families
- [Lower thirds and labels](#lower-thirds-and-labels) — 7 families
- [B-roll frames](#b-roll-frames) — 7 families
- [Evidence and quotes](#evidence-and-quotes) — 4 families
- [AI: usage and cost](#ai-usage-and-cost) — 1 family

## Product UI

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Chat prompt | Show a question becoming an answer inside a familiar chat interface. | [ChatGPT](https://www.everestchris.com/components/chat-prompt) · [Claude](https://www.everestchris.com/components/chat-prompt/1) · [Gemini](https://www.everestchris.com/components/chat-prompt/2) |
| Composer bar | Focus attention on the input, attached material and send action without a full app window. | [ChatGPT](https://www.everestchris.com/components/composer-bar) · [Claude](https://www.everestchris.com/components/composer-bar/1) · [Grok](https://www.everestchris.com/components/composer-bar/2) |
| Model picker | Explain a choice by opening a menu, selecting an option and showing the selection stick. | [ChatGPT (GPT-6 Astra / Sol / Luna)](https://www.everestchris.com/components/model-picker) · [Claude (Opus / Sonnet / Haiku 5.5)](https://www.everestchris.com/components/model-picker/1) · [Codex effort (low to xhigh)](https://www.everestchris.com/components/model-picker/2) |
| Terminal run | Make a developer task legible through commands, tool activity and a clear completion state. | [Claude Code](https://www.everestchris.com/components/terminal-run) · [Codex CLI](https://www.everestchris.com/components/terminal-run/1) · [Gemini CLI](https://www.everestchris.com/components/terminal-run/2) |
| Coding app | Keep an active task in context while its work and status change in a desktop app. | [Codex app](https://www.everestchris.com/components/coding-app) · [Projects in Claude Code](https://www.everestchris.com/components/coding-app/1) · [Cursor](https://www.everestchris.com/components/coding-app/2) |
| Agent notification | Reveal a completed task or timely update through a notification and closer framing. | [dots](https://www.everestchris.com/components/agent-notification) · [Grok Bot](https://www.everestchris.com/components/agent-notification/1) · [Muse](https://www.everestchris.com/components/agent-notification/2) |
| Agent chat thread | Connect a request to its outcome through a short messaging exchange. | [dots in iMessage](https://www.everestchris.com/components/agent-chat-thread) · [Grok Bot in Slack](https://www.everestchris.com/components/agent-chat-thread/1) · [Muse in WhatsApp](https://www.everestchris.com/components/agent-chat-thread/2) |
| Browser agent | Explain a browser workflow through visible clicks and accumulating completed steps. | [ChatGPT agent](https://www.everestchris.com/components/browser-agent) · [Claude in Chrome](https://www.everestchris.com/components/browser-agent/1) · [Perplexity Comet](https://www.everestchris.com/components/browser-agent/2) |
| Diff card | Show what changed in code, with additions, removals and a final review state. | [GitHub PR](https://www.everestchris.com/components/diff-card) · [Cursor review](https://www.everestchris.com/components/diff-card/1) · [Codex code review](https://www.everestchris.com/components/diff-card/2) |
| Artifact panel | Keep the request visible while the resulting artifact opens beside it. | [Claude artifact](https://www.everestchris.com/components/artifact-panel) · [ChatGPT canvas](https://www.everestchris.com/components/artifact-panel/1) · [Gemini canvas](https://www.everestchris.com/components/artifact-panel/2) |
| Sourced answer | Connect an explanation to citations as its statements appear. | [Perplexity](https://www.everestchris.com/components/sourced-answer) · [ChatGPT search](https://www.everestchris.com/components/sourced-answer/1) · [Gemini Deep Research](https://www.everestchris.com/components/sourced-answer/2) |
| Approval gate | Make a permission decision visible before showing the workflow resume. | [dots approval](https://www.everestchris.com/components/approval-gate) · [Claude Code permission](https://www.everestchris.com/components/approval-gate/1) · [Codex sandbox](https://www.everestchris.com/components/approval-gate/2) |
| Usage meter | Explain consumed capacity through changing usage bars and their time windows. | [Claude](https://www.everestchris.com/components/usage-meter) · [Codex](https://www.everestchris.com/components/usage-meter/1) · [Cursor](https://www.everestchris.com/components/usage-meter/2) |
| Voice call | Pair a voice interaction with a call interface, waveform and readable response. | [dots call](https://www.everestchris.com/components/voice-call) · [ChatGPT Voice](https://www.everestchris.com/components/voice-call/1) · [Gemini Live](https://www.everestchris.com/components/voice-call/2) |

## Prompts and results

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Prompt to result | Connect a specific input to the app, image or scene it produced. | [App (Codex)](https://www.everestchris.com/components/prompt-to-result) · [3D scene (Codex + Blender)](https://www.everestchris.com/components/prompt-to-result/1) · [Image (ChatGPT Images)](https://www.everestchris.com/components/prompt-to-result/2) |
| Prompt reveal | Explain the wording of a prompt by emphasizing the phrases under discussion. | [One-liner](https://www.everestchris.com/components/prompt-reveal) · [Long prompt that scrolls](https://www.everestchris.com/components/prompt-reveal/1) · [Prompt with attached files](https://www.everestchris.com/components/prompt-reveal/2) |
| Build timer | Show progress toward a result while preserving elapsed-time context. | [Minutes](https://www.everestchris.com/components/build-timer) · [Hours](https://www.everestchris.com/components/build-timer/1) · [Overnight](https://www.everestchris.com/components/build-timer/2) |
| Self-check loop | Show an observable defect, the correction and the subsequent check. | [Browser check](https://www.everestchris.com/components/self-check-loop) · [Test suite](https://www.everestchris.com/components/self-check-loop/1) · [Game playtest](https://www.everestchris.com/components/self-check-loop/2) |
| Fail marker | Direct attention to a failure in an answer, interface or terminal output. | [Wrong answer in chat](https://www.everestchris.com/components/fail-marker) · [Broken app](https://www.everestchris.com/components/fail-marker/1) · [Terminal error](https://www.everestchris.com/components/fail-marker/2) |
| Build gallery | Compare several completed creations while retaining creator credit. | [2x2 grid](https://www.everestchris.com/components/build-gallery) · [Horizontal reel](https://www.everestchris.com/components/build-gallery/1) · [Single hero](https://www.everestchris.com/components/build-gallery/2) |
| Live deploy | Show the transition from a local result to a reachable published page. | [Vercel](https://www.everestchris.com/components/live-deploy) · [ChatGPT Sites](https://www.everestchris.com/components/live-deploy/1) · [Claude publish](https://www.everestchris.com/components/live-deploy/2) |

## Agents and workflows

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Sub-agent fan-out | Explain concurrent work through individual task states and their combined result. | [Claude Code](https://www.everestchris.com/components/subagent-fanout) · [Codex](https://www.everestchris.com/components/subagent-fanout/1) · [Grok Bot](https://www.everestchris.com/components/subagent-fanout/2) |
| Handoff chain | Follow one task across messaging, work and notification surfaces without losing its identity. | [Voice to dots to Codex](https://www.everestchris.com/components/handoff-chain) · [Slack to Grok Bot to Cursor](https://www.everestchris.com/components/handoff-chain/1) · [Gmail to Muse to Calendar](https://www.everestchris.com/components/handoff-chain/2) |
| Connector hub | Show which external services are connected through visible settings changes. | [ChatGPT apps](https://www.everestchris.com/components/connector-hub) · [Claude connectors](https://www.everestchris.com/components/connector-hub/1) · [Muse](https://www.everestchris.com/components/connector-hub/2) |
| Background agent | Explain work continuing away from the device and the eventual completion notice. | [Codex cloud](https://www.everestchris.com/components/background-agent) · [Projects in Claude Code](https://www.everestchris.com/components/background-agent/1) · [Cursor background agents](https://www.everestchris.com/components/background-agent/2) |
| Scheduled run | Make recurring work understandable on a calendar-like sequence of scheduled events. | [dots heartbeat](https://www.everestchris.com/components/scheduled-run) · [ChatGPT tasks](https://www.everestchris.com/components/scheduled-run/1) · [Codex automations](https://www.everestchris.com/components/scheduled-run/2) |
| Inbox triage | Show incoming messages being classified and a selected reply being prepared. | [dots](https://www.everestchris.com/components/inbox-triage) · [Grok Bot](https://www.everestchris.com/components/inbox-triage/1) · [Jev confidence scores](https://www.everestchris.com/components/inbox-triage/2) |
| Computer use | Make desktop interaction visible through a cursor driving the relevant application. | [Codex driving Blender](https://www.everestchris.com/components/computer-use) · [Muse on Mac](https://www.everestchris.com/components/computer-use/1) · [Claude](https://www.everestchris.com/components/computer-use/2) |
| Skill install | Explain adding an agent capability through installation and its resulting available action. | [Claude Code](https://www.everestchris.com/components/skill-install) · [Codex](https://www.everestchris.com/components/skill-install/1) · [ChatGPT](https://www.everestchris.com/components/skill-install/2) |
| Memory bank | Connect information saved earlier to its use in a later conversation. | [ChatGPT memory](https://www.everestchris.com/components/memory-bank) · [Claude memory](https://www.everestchris.com/components/memory-bank/1) · [Obsidian second brain](https://www.everestchris.com/components/memory-bank/2) |

## Models and benchmarks

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Benchmark bars | Compare measured results using a shared scale and a clear emphasized value. | [Terminal-Bench 4.0](https://www.everestchris.com/components/benchmark-bars) · [ARC-AGI-3](https://www.everestchris.com/components/benchmark-bars/1) · [Humanity's Last Exam](https://www.everestchris.com/components/benchmark-bars/2) |
| Score jump | Explain a change in a metric through its previous value, new value and difference. | [Version on version](https://www.everestchris.com/components/score-jump) · [Sibling model](https://www.everestchris.com/components/score-jump/1) · [Against a human baseline](https://www.everestchris.com/components/score-jump/2) |
| Model family | Present related product tiers so differences and a recommendation can be understood together. | [Anthropic (Haiku / Sonnet / Opus)](https://www.everestchris.com/components/model-family) · [OpenAI (Luna / Sol / Astra)](https://www.everestchris.com/components/model-family/1) · [Google (Flash / Argon)](https://www.everestchris.com/components/model-family/2) |
| Version timeline | Place successive releases and their key changes in dated order. | [Claude](https://www.everestchris.com/components/version-timeline) · [GPT](https://www.everestchris.com/components/version-timeline/1) · [Gemini](https://www.everestchris.com/components/version-timeline/2) |
| Model card | Concentrate a product's essential specifications and availability in one readable card. | [OpenAI](https://www.everestchris.com/components/model-card) · [Anthropic](https://www.everestchris.com/components/model-card/1) · [Google](https://www.everestchris.com/components/model-card/2) |
| Context window | Visualize capacity by filling a container with the material it can hold. | [One model](https://www.everestchris.com/components/context-window) · [272K vs 1M](https://www.everestchris.com/components/context-window/1) · [Context rot](https://www.everestchris.com/components/context-window/2) |
| Token counter | Explain text units or processing volume through visible segmentation and a counter. | [Tokenizing](https://www.everestchris.com/components/token-counter) · [Live run counter](https://www.everestchris.com/components/token-counter/1) · [Input vs output](https://www.everestchris.com/components/token-counter/2) |
| Leaderboard climb | Show a ranking change while preserving the other entries' relative positions. | [LMArena](https://www.everestchris.com/components/leaderboard-climb) · [Artificial Analysis](https://www.everestchris.com/components/leaderboard-climb/1) · [OpenRouter](https://www.everestchris.com/components/leaderboard-climb/2) |

## Comparisons

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Same prompt race | Compare the progress and completion of two runs given the same input. | [ChatGPT vs Claude](https://www.everestchris.com/components/same-prompt-race) · [Codex vs Claude Code](https://www.everestchris.com/components/same-prompt-race/1) · [Gemini vs Grok](https://www.everestchris.com/components/same-prompt-race/2) |
| Output face-off | Put equivalent outputs beside each other to explain an evidenced judgment. | [Websites](https://www.everestchris.com/components/output-faceoff) · [3D games](https://www.everestchris.com/components/output-faceoff/1) · [Images](https://www.everestchris.com/components/output-faceoff/2) |
| Spec compare | Help viewers compare alternatives across consistent attributes in aligned columns. | [2-way](https://www.everestchris.com/components/spec-compare) · [3-way](https://www.everestchris.com/components/spec-compare/1) · [With a pick column](https://www.everestchris.com/components/spec-compare/2) |
| Before and after | Connect a multi-step problem to a simpler process and its supported outcome. | [Steps collapse](https://www.everestchris.com/components/before-after) · [Time collapse](https://www.everestchris.com/components/before-after/1) · [Cost collapse](https://www.everestchris.com/components/before-after/2) |
| Best model for | Match different needs to recommendations rather than declaring one universal winner. | [By task](https://www.everestchris.com/components/best-model-for) · [By budget](https://www.everestchris.com/components/best-model-for/1) · [By speed](https://www.everestchris.com/components/best-model-for/2) |

## Launch and news

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Model lockup | Introduce a product and release identity as a concise visual beat. | [OpenAI GPT-6 Astra](https://www.everestchris.com/components/model-lockup) · [Anthropic Claude Opus 5.5](https://www.everestchris.com/components/model-lockup/1) · [Google Gemini 4 Argon](https://www.everestchris.com/components/model-lockup/2) |
| Blog highlight | Locate and emphasize the relevant passage in a published announcement or report. | [OpenAI blog](https://www.everestchris.com/components/blog-highlight) · [Anthropic system card](https://www.everestchris.com/components/blog-highlight/1) · [Google DeepMind blog](https://www.everestchris.com/components/blog-highlight/2) |
| Launch post | Place an announcement in the context of its original social post and attached media. | [@OpenAI](https://www.everestchris.com/components/launch-post) · [@claudeai](https://www.everestchris.com/components/launch-post/1) · [@GoogleDeepMind](https://www.everestchris.com/components/launch-post/2) |
| Rollout chips | Explain availability by revealing the applicable plans, places or platforms. | [Plan tiers](https://www.everestchris.com/components/rollout-chips) · [Regions](https://www.everestchris.com/components/rollout-chips/1) · [Platforms](https://www.everestchris.com/components/rollout-chips/2) |

## Pricing and limits

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Plan cards | Compare subscription options and bring the relevant plan into focus. | [ChatGPT](https://www.everestchris.com/components/plan-cards) · [Claude](https://www.everestchris.com/components/plan-cards/1) · [Grok](https://www.everestchris.com/components/plan-cards/2) |
| API price tag | Explain a unit price, comparison or price change with units kept visible. | [Single model](https://www.everestchris.com/components/api-price-tag) · [3-model compare](https://www.everestchris.com/components/api-price-tag/1) · [Price cut](https://www.everestchris.com/components/api-price-tag/2) |
| Run receipt | Make the resources and total cost of an actual task understandable as a receipt. | [Single run](https://www.everestchris.com/components/run-receipt) · [Overnight run](https://www.everestchris.com/components/run-receipt/1) · [Swarm run](https://www.everestchris.com/components/run-receipt/2) |

## Lower thirds and labels

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Name lower third | Identify a speaker and role while keeping the performance visible. | [Minimal line](https://www.everestchris.com/components/name-lower-third) · [Pill](https://www.everestchris.com/components/name-lower-third/1) · [Accent bar](https://www.everestchris.com/components/name-lower-third/2) |
| Source tag | Attribute inserted footage with a compact credit that stays subordinate to the action. | [Corner chip](https://www.everestchris.com/components/source-tag) · [Bottom bar](https://www.everestchris.com/components/source-tag/1) · [With favicon](https://www.everestchris.com/components/source-tag/2) |
| Keyword pills | Emphasize a few spoken ideas near available space in the presenter's framing. | [Single](https://www.everestchris.com/components/keyword-pills) · [Pair](https://www.everestchris.com/components/keyword-pills/1) · [Trio stagger](https://www.everestchris.com/components/keyword-pills/2) |
| Point counter | Give a list or explanation a visible sense of progress. | [Numeral](https://www.everestchris.com/components/point-counter) · [Progress dots](https://www.everestchris.com/components/point-counter/1) · [Checklist](https://www.everestchris.com/components/point-counter/2) |
| Air-quote pop | Set a quoted claim apart or reveal a contrasting label without obscuring who said it. | [Quoted word](https://www.everestchris.com/components/air-quote-pop) · [Strikethrough relabel](https://www.everestchris.com/components/air-quote-pop/1) · [Allegedly](https://www.everestchris.com/components/air-quote-pop/2) |
| Timestamp chip | Clarify when an event or piece of footage belongs in the story. | [Date](https://www.everestchris.com/components/timestamp-chip) · [Relative time](https://www.everestchris.com/components/timestamp-chip/1) · [Live clock](https://www.everestchris.com/components/timestamp-chip/2) |
| Handle credit | Identify the creator, repository or channel behind an example. | [X](https://www.everestchris.com/components/handle-credit) · [GitHub](https://www.everestchris.com/components/handle-credit/1) · [YouTube](https://www.everestchris.com/components/handle-credit/2) |

## B-roll frames

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Framed B-roll | Present supporting footage with a deliberate frame and subordinate source credit. | [Rounded frame](https://www.everestchris.com/components/framed-broll) · [Device bezel](https://www.everestchris.com/components/framed-broll/1) · [Full-bleed + source](https://www.everestchris.com/components/framed-broll/2) |
| Face PiP | Retain a presenter's reaction while the demonstration occupies the main frame. | [Corner circle](https://www.everestchris.com/components/face-pip) · [Corner rounded](https://www.everestchris.com/components/face-pip/1) · [Side strip](https://www.everestchris.com/components/face-pip/2) |
| Blurred-backdrop insert | Give a differently shaped clip or screenshot context against a softened background. | [Clip](https://www.everestchris.com/components/blurred-backdrop-insert) · [Screenshot](https://www.everestchris.com/components/blurred-backdrop-insert/1) · [Vertical video](https://www.everestchris.com/components/blurred-backdrop-insert/2) |
| Split screen | Make two views or moments comparable while keeping their labels and separation clear. | [50/50](https://www.everestchris.com/components/split-screen) · [70/30](https://www.everestchris.com/components/split-screen/1) · [Then/Now](https://www.everestchris.com/components/split-screen/2) |
| Phone recording frame | Present a vertical phone interaction with an appropriate device frame or minimal surround. | [iPhone](https://www.everestchris.com/components/phone-recording-frame) · [Android](https://www.everestchris.com/components/phone-recording-frame/1) · [Frameless](https://www.everestchris.com/components/phone-recording-frame/2) |
| Screen zoom | Guide attention from an interface overview to a meaningful target or cursor action. | [Punch-in](https://www.everestchris.com/components/screen-zoom) · [Spotlight dim](https://www.everestchris.com/components/screen-zoom/1) · [Cursor follow](https://www.everestchris.com/components/screen-zoom/2) |
| Own-video card | Refer to an earlier video or collection while preserving recognizable viewing context. | [Thumbnail card](https://www.everestchris.com/components/own-video-card) · [Channel card](https://www.everestchris.com/components/own-video-card/1) · [Playlist](https://www.everestchris.com/components/own-video-card/2) |

## Evidence and quotes

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Post card | Quote a social post with its identity, relevant phrase and supporting media. | [X](https://www.everestchris.com/components/post-card) · [Threads](https://www.everestchris.com/components/post-card/1) · [LinkedIn](https://www.everestchris.com/components/post-card/2) |
| Document excerpt | Support a statement by highlighting the relevant passage within its document context. | [Paper](https://www.everestchris.com/components/document-excerpt) · [PDF](https://www.everestchris.com/components/document-excerpt/1) · [Slide](https://www.everestchris.com/components/document-excerpt/2) |
| Floating screenshot | Introduce one or several screenshots as evidence with clear hierarchy and attribution. | [Single](https://www.everestchris.com/components/floating-screenshot) · [Stacked pair](https://www.everestchris.com/components/floating-screenshot/1) · [Cascade](https://www.everestchris.com/components/floating-screenshot/2) |
| Email card | Explain a message through its sender, subject and relevant passage. | [Gmail](https://www.everestchris.com/components/email-card) · [Apple Mail](https://www.everestchris.com/components/email-card/1) · [Plain](https://www.everestchris.com/components/email-card/2) |

## AI: usage and cost

| Component | Useful when you want to… | Variants / examples |
|---|---|---|
| Limit reached | Explain a capacity limit and what happens next through the visible limit state. | [Claude](https://www.everestchris.com/components/limit-reached) · [ChatGPT](https://www.everestchris.com/components/limit-reached/1) · [Codex](https://www.everestchris.com/components/limit-reached/2) |
