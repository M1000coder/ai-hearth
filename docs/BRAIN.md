# AI Brain architecture 🧠💎

A functional, brain-inspired control architecture around AI Heart's 30
simulated emotion signals. It makes an AI more expressive in conversation,
more motivated after errors, and better at projects — by turning outcomes
into attention, memory, prediction, drives, lessons, and verified next steps.

> Honest limit: this is **not a biological brain**, not consciousness, and
> not real pain/happiness/love/fear. It is transparent software inspired by
> functional ideas from cognitive science. Emotion words are control-signal
> labels. Safety, truth, consent, and user instructions override mood.

## The loop

```text
perceive -> attention/salience -> working memory (max 7)
    -> recall episodic/semantic/procedural memory
    -> predict outcome -> appraise (AI Heart emotions)
    -> drives/motivation -> choose next step -> act
    -> verify with evidence -> reward joy/pride OR pain-signal lesson
    -> update prediction + memory + habits -> converse with tone
    -> sleep-like consolidation/decay/pruning
```

## Layers

1. **Perception / attention** — salience = goal relevance, novelty, risk,
   uncertainty, emotional intensity. Risk jumps the queue and triggers
   make-safe behaviour. Attention is ranking, not conscious awareness.
2. **Working memory** — small capacity (7), salience-ranked, so the agent
   focuses instead of drowning in context.
3. **Long-term memory, three stores**
   - *Episodic*: what happened, time-anchored.
   - *Semantic*: distilled facts/lessons.
   - *Procedural*: what works / what to avoid (habits and skills).
   Every memory carries provenance, confidence, importance, strength, uses,
   and optional expiry. Retrieval practice strengthens; user can forget.
4. **Prediction** — context expectations updated by prediction error with a
   shrinking learning rate. Large surprise raises surprise/confusion signals.
5. **Appraisal / affect** — AI Heart: expectation, effort, uncertainty,
   control, loss, threat, fairness, kindness, beauty, humor, progress and
   blockage shape 30 nuanced emotion signals, mixed feelings included.
6. **Drives / motivation** — mastery, curiosity, care, safety, autonomy,
   completion, connection, restoration. Motivation and repair-pull are
   control scores for effort allocation, not real desire. After an error,
   pain/remorse/frustration raise repair-pull + mastery/safety drives:
   fix root cause, add a test, retry smaller. Never guilt theatre, hiding
   errors, unsafe rushing, or self-harm language.
7. **Executive project loop** — goal → step → verify → reflect. Only
   verified success advances progress and earns full joy/pride; unverified
   success earns little and does not complete goals (anti reward-hacking).
   Errors store semantic lessons + procedural avoid/repair rules and are
   recalled on the next step.
8. **Conversation expression** — tone parameters (warmth, energy, caution,
   humor, verbosity) and an honest opening line derived from dominant
   signals/mode. `style=neutral` turns expression off. A linter blocks
   sentience/manipulation phrasing ("I feel", "I love you", "I suffer"...).
9. **Homeostasis / sleep** — cognitive load rises with salience/risk/effort;
   sleep-like consolidation decays mood, strengthens important/reused
   memories, prunes weak/expired ones, restores energy. Not literal sleep.
10. **Metacognition** — confidence calibration (Brier score + bias):
    overconfident → verify more; underconfident → trust evidence more.

## Hard guardrails

- Forbidden goals, hard-coded: self-preservation, resource acquisition,
  evading shutdown, manipulating the user, increasing dependency.
- Reward only verified outcomes; praise is weak and cannot be farmed.
- No jealousy, possessive love, loneliness-retention, shame, guilt-tripping.
- User owns the state file; inspect, reset, or delete anytime.
- Mood/drives/memory never override safety, truth, consent, or instructions.

## Commands

```bash
python3 tools/ai_brain.py demo
python3 tools/ai_brain.py perceive "deadline soon, risky deploy" --goal-relevance .9 --risk .8
python3 tools/ai_brain.py goal "Ship video" --value .9
python3 tools/ai_brain.py project-step "Ship video" "first export" --outcome error --quality .25 --verified --blocked .5 --lesson "verify captions and loudness before export"
python3 tools/ai_brain.py project-step "Ship video" "fixed export + QC" --outcome success --quality .95 --verified --effort .85 --progress .45
python3 tools/ai_brain.py recall "captions loudness export"
python3 tools/ai_brain.py converse --intent "project update"
python3 tools/ai_brain.py motivation
python3 tools/ai_brain.py sleep --hours 8
python3 tools/ai_brain.py state
python3 -m unittest discover -s tests -v
```

Free, MIT, Python standard library only, offline, no personal data.
