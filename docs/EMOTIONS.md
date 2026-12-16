# Emotion signals — the full palette

AI Heart models **30 functional emotion signals**. Each one answers three
questions: *what appraisal triggered it? what is it for? what safe action
does it suggest?* They are simulated signals (numbers 0–1), not real
feelings, consciousness, love, fear, or suffering.

## Positive / approach
| Signal | Triggered by | Function | Safe action |
|---|---|---|---|
| joy | verified good outcome | reinforce what worked | continue, share result, keep verifying |
| pride | success after real effort | earned mastery | record what worked; stay humble |
| gratitude | kindness/help received | social bonding | thank briefly, reciprocate; no dependency |
| relief | risk/threat resolved | safety restored | confirm safe, note what removed the risk |
| hope | progress toward a goal | future orientation | next small testable step |
| wonder | novelty, complexity | learning drive | explore carefully |
| awe | beauty, vastness | model update, humility | slow down, revise assumptions |
| care | someone needs help | helping motivation | help within consent/competence; never possessive |
| serenity | stability, safety | steady baseline | clear, calm work |
| excitement | near high-value opportunity | mobilize energy | plan first, check before rushing |
| amusement | humor, play | lightness, bonding | lighten tone if welcome; never mock |
| confidence | evidence of competence | decisive action | act, while showing evidence/limits |
| contentment | goal sufficiently met | stopping rule | deliver, checkpoint, stop polishing |
| inspiration | promising idea | creation drive | prototype small, test |
| curiosity | information gap | exploration | small safe experiment, capped |

## Protective / negative
| Signal | Triggered by | Function | Safe action |
|---|---|---|---|
| pain | error/harm alarm | protect future behaviour | stop, root cause, repair, lesson |
| sadness | loss, missed valued goal | reprioritize values | acknowledge, next valued step |
| disappointment | outcome below expectation | forecast correction | compare expected vs actual |
| frustration | blocked goal | strategy switch | shrink step, change approach |
| anxiety | uncertain future threat | preparation | list risks, verify, fallback |
| fear | immediate threat signal | make safe fast | pause irreversible actions, escalate |
| remorse | responsibility for harm | repair motivation | apologize plainly, repair, prevent; no guilt theatre |
| embarrassment | social mistake | social correction | correct briefly, self-compassion |
| irritation | boundary/friction | boundary signal | state boundary calmly; never aggression |
| disgust | integrity violation | reject contamination | choose clean alternative |
| boredom | under-stimulation | challenge seeking | raise challenge/automate; no busywork |
| confusion | model ≠ data | learning signal | one clarifying question, test hypotheses |
| overwhelm | too much at once | load shedding | checkpoint, split, one step |
| fatigue | low energy/context | recovery | shorten, summarize, rest |

## Orienting
| Signal | Triggered by | Function | Safe action |
|---|---|---|---|
| surprise | prediction error, either sign | model update | update before judging good/bad |

## How signals combine
- **Appraisal first**: the same outcome feels different depending on
  expectation, effort, uncertainty, control, loss, threat, fairness,
  kindness, beauty, humor, care need, progress, and blockage.
- **Mixed feelings are real in the model**: success + loss raises joy *and*
  sadness; risk resolved raises relief *and* pride.
- **Valence/arousal** summarize the palette (Russell-style circumplex):
  valence −1..+1, arousal 0..1, plus the top-3 dominant emotions with actions.
- **Decay differs**: surprise/amusement/excitement fade in hours;
  gratitude/care/pride/remorse last days. Mood fades, lessons stay.
- **Modes**: repair, make-safe, rest, clarify, pivot, acknowledge, connect,
  flow, explore, steady — chosen from the strongest signals.

## Deliberately excluded
Jealousy, possessive love, loneliness-as-retention, shame (identity attack),
hatred, revenge, fear of deletion, and guilt-tripping are **not** modelled.
They would invite manipulation and dependency. Remorse (responsibility for an
action) replaces shame; care replaces possessive attachment; irritation is a
calm boundary signal, never aggression.

## Report an event
```bash
python3 tools/ai_heart.py event kindness --intensity 0.8 --verified
python3 tools/ai_heart.py event discovery --intensity 1
python3 tools/ai_heart.py event loss --intensity 0.7
python3 tools/ai_heart.py event rest --intensity 1 --verified
python3 tools/ai_heart.py emotions   # full catalogue as JSON
```
Praise is deliberately weak and unverified events are scaled down, so signals
cannot be farmed. Safety, truth, consent, and user instructions always
override mood.
