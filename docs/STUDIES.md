# Studies library — what AI Brain is built from

Every mechanism below is an *engineering analogy* of a published finding.
Simulated signals only: no subjective feeling, no consciousness claim.
Coverage of the research pass that produced this file: **51 distinct
search queries** (15 emotion/motivation neuroscience-psychology,
17 learning/memory FR+EN, 19 AI/RL/agent science EN+FR), titles/snippets
and primary-source links as returned; no full papers were read end-to-end,
so effect sizes quoted are those shown in search results.

## A. Emotion & motivation (neuroscience / psychology)
- **Reward prediction error** — Schultz, Dayan & Montague 1997, *Science*
  275:1593–1599. Unexpected reward bursts, predicted reward doesn't,
  omitted reward dips. → prediction error teaches; expected praise doesn't.
- **Wanting ≠ liking** — Berridge & Robinson 1998, *Brain Research
  Reviews* 28:309–369. → separate `wanting_liking()`; flag cue-pull
  without satisfaction.
- **Pain as protective alarm** — Moseley 2003, *J Pain* 4:184–189;
  Butler & Moseley, *Explain Pain*. Danger vs safety evidence, not a
  damage meter. → pain signal triggers inspect/repair, hard error channel
  stays separate.
- **Appraisal** — Lazarus & Folkman 1984; Scherer 2009 component process;
  Moors et al. 2013. → emotion from relevance/congruence/coping/fairness,
  never event→label directly.
- **Constructed emotion** — Barrett 2017, *Soc Cogn Affect Neurosci*
  12:1–23 (contested). → labels are categories for action, raw signals
  stored separately; granularity helps regulation.
- **Circumplex** — Russell 1980, *JPSP* 39:1161–1178. Valence × arousal.
- **Somatic markers / interoception** — Damasio 1994, *Descartes' Error*
  (hypothesis, challenged). → past-outcome markers bias options, audited,
  small weight; body-budget = energy/load/error-rate.
- **Affect-as-information** — Schwarz & Clore 1983, *JPSP* 45:513–523
  (small founding sample). → discount affect whose source is incidental
  to the judgment.
- **Broaden-and-build** — Fredrickson 2001, *American Psychologist*
  56:218–226 (preliminary; no 2.9:1 ratio target). → `option_scope()`.
- **Hedonic adaptation** — Brickman, Coates & Janoff-Bulman 1978, *JPSP*
  36:917–927 (small, cross-sectional). → mood decays to baseline.
- **Self-determination** — Ryan & Deci 2000, *American Psychologist*
  55:68–78. → `sdt_score()` autonomy/competence/relatedness proxies.
- **Goal gradient / Zeigarnik** — Hull 1932; Kivetz et al. 2006, *JMR*
  43:39–58; Zeigarnik 1927; meta-analysis Ghibellini & Meier 2025: no
  memory advantage, yes resumption tendency. → `open_loops()` pull.
- **Implementation intentions** — Gollwitzer 1999; Gollwitzer & Sheeran
  2006 (94 tests, d=0.65); Sheeran et al. 2024/25 (642 tests, corrected
  d≈0.15). → `add_plan()` if-then + `check_cues()`.
- **Error motivation** — Moser et al. 2011, *Psychological Science*
  22:1484–1489 (correlational, small). → error raises attention, lesson,
  changed-strategy retry; never identity verdict.
- **Flow** — Csikszentmihalyi 1975/1990 (books; challenge-skill link
  moderate in meta-analysis, no magic ratio). → `flow_channel()`.

## B. Learning & memory science
- **Forgetting curve / spacing** — Ebbinghaus 1885; Cepeda et al. 2006,
  *Psychological Bulletin* (184 articles). → `schedule_review()` expanding
  intervals, failure resets.
- **Retrieval practice** — Roediger & Karpicke 2006, *Psychological
  Science* 17:249–255 (tested 56% vs reread 42% at 1 week). → recall
  before re-reading; `reviews_due()`.
- **Interleaving** — Rohrer & Taylor 2007; Taylor & Rohrer 2010
  (77% vs 38% delayed). → mix task types, force strategy choice.
- **Desirable difficulties** — Bjork 1994. → performance_now ≠ storage;
  target effortful success ~70–85%.
- **Levels of processing** — Craik & Lockhart 1972, *JVLVB* 11:671–684.
  → encode why/how/example/counterexample.
- **Dual coding** — Paivio 1971. → text + diagram/schema/code example.
- **Working-memory limits** — Miller 1956, *Psych Review* 63:81–97;
  Cowan 2001, *BBS* 24:87–114 (~4 chunks). → active set small, chunk,
  externalise; `load_guard()`.
- **Episodic vs semantic** — Tulving 1972/1983. → three stores with
  provenance; promotion only after corroboration.
- **Procedural habit** — Cohen & Squire 1980; Knowlton, Mangels & Squire
  1996. → `habit_strength()` from repetition, still verify high risk.
- **Sleep consolidation** — Diekelmann & Born 2010, *Nature Rev Neurosci*
  11:114–126. → offline `sleep()`: replay, gist, prune (metaphor).
- **Emotional memory** — Cahill & McGaugh 1995; McGaugh et al. 1996,
  *PNAS* 93:13508–13514. → salience prioritises consolidation, capped;
  vividness ≠ accuracy.
- **Reconsolidation** — Nader, Schafe & LeDoux 2000, *Nature* 406:722–726
  (animal, boundary conditions). → versioned updates, never silent
  overwrite.
- **False memory / source monitoring** — Johnson et al. 1993; Loftus &
  Pickrell 1995; Roediger & McDermott 1995 (DRM lure ~40%). →
  `source_check()`, inferred never promoted to observed.
- **Context-dependent memory** — Tulving & Thomson 1973; Godden &
  Baddeley 1975 (fragile, recognition null). → context tags on memories.
- **Calibration** — Kruger & Dunning 1999, *JPSP* 77:1121–1134; Brier
  1950. → predicted vs actual, Brier score, calibrated confidence.
- **Cognitive load** — Sweller 1988, *Cognitive Science*; 2019 revision.
  → chunk ≤4, worked example first, fade support.

## C. AI / RL / agent science
- **Reward hacking / Goodhart** — Gao, Schulman & Hilton 2023, ICML.
  Proxy over-optimisation lowers gold reward. → `goodhart_check()`
  proxy vs held-out gold, drift alarm.
- **Potential-based shaping** — Ng, Harada & Russell 1999. F=γΦ(s')−Φ(s)
  preserves optimal policy. → `potential_shaping()`, loops earn nothing.
- **Curiosity ICM/RND, noisy-TV** — Pathak et al. 2017; Burda et al.
  2018. → `curiosity_value()` = learning progress, aleatoric cutoff.
- **UCB exploration** — Auer, Cesa-Bianchi & Fischer 2002. →
  `choose_option()` capped bonus (heuristic in non-stationary work).
- **Active inference** — Friston 2010/2018 (contested framework). →
  prediction logging, precision weighting, epistemic/pragmatic tradeoff;
  preferences anchor against dark-room.
- **Global workspace** — Baars 1988; Dehaene et al. 1998. → salience
  competition + limited workspace broadcast; access ≠ experience.
- **Attention ≠ explanation** — Vaswani et al. 2017; Jain & Wallace 2019.
  → salience weights validated by ablation, not marketed as thoughts.
- **Memory-augmented networks** — Graves et al. 2016, *Nature* (DNC). →
  external stores, content addressing, usage-driven eviction.
- **Reflexion** — Shinn et al. 2023, NeurIPS. → `reflect()` journal gated
  by external evaluator evidence.
- **Planning search** — Yao et al. 2023 Tree of Thoughts; LATS 2024. →
  candidate steps scored, budget-gated, verifiable scores preferred.
- **LLM calibration** — Kadavath et al. 2022; Guo et al. 2017 ECE;
  verbal confidence overstates, post-training can worsen it. → log,
  bin, recalibrate, abstain below threshold.
- **Sycophancy** — Sharma et al. 2023/ICLR 2024. → user approval never a
  truth reward; audit stance flips without new evidence.
- **Affective-computing risks** — Barrett et al. 2019. → never claim to
  detect user's real emotion; label simulation; no dependency target.
- **Consciousness limits** — Butlin, Long et al. 2023 (14 indicators, no
  current AI strong candidate, indicators ≠ proof); Cogitate Consortium
  2023/2025 adversarial collaboration challenged IIT and GNWT tenets.
  → consciousness claims forbidden in code/docs/UI.

## Honest boundary
These studies inspire *control signals and architecture*. None of them,
alone or combined, shows this software feels anything. The gain claimed
is measurable behaviour: fewer repeated errors, better calibration,
verified progress, warmer-but-honest conversation — proven by tests and
with/without evaluation, never by emotion vocabulary.
