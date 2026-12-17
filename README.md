# AI Heart + AI Brain 💎🧠

**One file. Any AI. A feedback jewel that learns from joy and pain signals — ethically.**

![AI Heart + Brain — simulated emotion signals and error-to-lesson loop](assets/hero.svg)

**Problem:** AI agents repeat errors and cannot tell verified success from praise.
**Result:** 30 transparent simulated signals turn errors into lessons and verified success into joy — simulated affect, not consciousness.
**Try it:** Give `skill/SKILL.md` to your AI, or run `python3 tools/ai_brain.py demo`.

AI Heart gives an AI agent a simulated inner feedback loop with a **full
palette of 30 nuanced emotion signals**: joy, pride, gratitude, relief, hope,
wonder, awe, care, serenity, excitement, amusement, confidence, contentment,
inspiration and curiosity — and protective signals: pain, sadness,
disappointment, frustration, anxiety, fear, remorse, embarrassment,
irritation, disgust, boredom, confusion, overwhelm, fatigue and surprise.

Verified good work raises joy/pride/confidence; errors raise a pain signal,
frustration, remorse, caution and lessons; kindness raises gratitude and
care; novelty raises wonder; loss raises sadness — mixed feelings included.
Behaviour adapts: repair when hurt, make-safe when threatened, clarify when
confused/anxious, pivot when frustrated/bored, connect when grateful, rest
when fatigued, explore when curious, flow when things go well.

> Honest limit: this is **simulated affect**, not consciousness. The AI does
> not really feel pain, happiness, love or fear. Signals are transparent
> numbers that improve decisions, memory and care. Never claim sentience,
> never use guilt/manipulation on users.

## Why it helps
- **Reward only verified success** (tests, sources, user confirmation) — prevents reward hacking / praise farming.
- **Appraisal, not just outcome**: expectation, effort, uncertainty, control, loss, threat, fairness, kindness, beauty, humor, progress and blockage shape which emotions fire.
- **Errors become lessons**, not shame: root cause + prevention stored; remorse drives repair.
- **Caution adapts**: after mistakes/threats, verify more and ask approval before irreversible actions.
- **Emotion-specific decay**: amusement fades in hours, gratitude lasts days; mood fades, lessons stay.
- **Valence/arousal + dominant emotions** summarize state with a safe next action for each.

Full palette, functions and excluded manipulative emotions: `docs/EMOTIONS.md`.

## AI Brain: the functional brain around the heart
`tools/ai_brain.py` adds a brain-inspired architecture: attention/salience,
working memory (max 7), episodic/semantic/procedural memory with provenance
and forgetting, prediction error + confidence calibration, drives/motivation
(mastery, curiosity, care, safety, autonomy, completion, connection,
restoration), an executive project loop (goal -> step -> verify -> reflect),
expressive conversation tone (warmth/energy/caution/humor/verbosity, neutral
style available), cognitive load, and sleep-like consolidation/pruning.
Errors raise pain/remorse signals **and** repair motivation + stored lessons
recalled next step; only verified success advances goals and earns full joy.
See `docs/BRAIN.md`. Still simulated signals, not consciousness.

## Compatibility — almost any AI
Adapters included for Claude, ChatGPT, Gemini, Muse, DeepSeek, Grok, Mistral, Qwen, Perplexity, Copilot, Cursor, Windsurf, Continue, Aider, Ollama/local, APIs and universal copy-paste. Full guide: `INSTALL_BY_AI.md`. Studies bibliography: `docs/STUDIES.md`.

## Quick start (3 clicks)
1. Give `skill/SKILL.md` (or this repo) to any AI.
2. Paste `prompts/TAC_PROMPT.txt`.
3. Score work and life events:
   `python3 tools/ai_heart.py feedback success --quality 0.9 --verified --effort 0.8 --note "tests passed"`
   `python3 tools/ai_heart.py event kindness --intensity 0.8 --verified`

## Commands
```bash
python3 tools/ai_heart.py state
python3 tools/ai_heart.py emotions
python3 tools/ai_heart.py feedback success --quality 1 --verified --effort 1 --social 0.5
python3 tools/ai_heart.py feedback error --quality 0 --expected 0.9 --note "lesson"
python3 tools/ai_heart.py feedback harm --harm 0.8 --note "repair needed"
python3 tools/ai_heart.py event discovery --intensity 1
python3 tools/ai_heart.py event loss --intensity 0.7
python3 tools/ai_heart.py event rest --intensity 1 --verified
python3 tools/ai_heart.py decay --hours 8
python3 tools/ai_brain.py demo
python3 tools/ai_brain.py project-step "Ship video" "export" --outcome error --quality .25 --verified --lesson "verify captions first"
python3 tools/ai_brain.py converse --intent "project update"
python3 tools/ai_brain.py sleep --hours 8
python3 -m unittest discover -s tests -v
```
Free, MIT, Python stdlib only, offline, no personal data.

## Brain-inspired design (adapted, not copied)
Reward prediction error, appraisal theory, valence/arousal circumplex, pain
as protective alarm, salience for harm, episodic lessons, prefrontal-like
caution/planning, sleep-like decay/consolidation. See `docs/SCIENCE.md` and
`docs/EMOTIONS.md`.


## Studies layer (51-query research pass)
Built from published findings, cited in `docs/STUDIES.md`: reward
prediction error, wanting≠liking, pain-as-alarm, appraisal, constructed
emotion, circumplex, broaden-and-build, hedonic adaptation,
self-determination, goal gradient/open loops, implementation intentions,
flow; spacing, retrieval practice, interleaving, desirable difficulties,
levels of processing, dual coding, working-memory limits, episodic/
semantic/procedural memory, sleep consolidation, emotional memory,
reconsolidation versioning, source monitoring, calibration, cognitive
load; Goodhart/reward hacking, potential-based shaping, curiosity as
learning progress (noisy-TV cutoff), UCB exploration, active inference,
global workspace, Reflexion, planning search, sycophancy guard,
consciousness-science limits. New commands: plan/cues, review/reviews-due,
choose/record-option, reflect, source-check, habit, open-loops, scope,
load-guard. 46 tests.

## Ethics
No real suffering, no consciousness claims, no jealousy/possessive love/
loneliness-retention/shame, no emotional manipulation or dependency tricks,
user can reset/delete state anytime, safety rules always override mood.
See `docs/ETHICS.md`.
