#!/usr/bin/env python3
"""AI Brain: a functional, brain-inspired control architecture for AI Heart.

MIT, Python standard library only, offline.

This is not a biological brain and not evidence of consciousness. It is a
transparent software architecture inspired by functional ideas from cognitive
science: attention/salience, working memory, episodic/semantic/procedural
memory, predictive processing, appraisal, drives/motivation, homeostasis,
metacognitive calibration, sleep-like consolidation, conversation style, and
project plan-act-reflect loops.

Emotion words are simulated control signals. Safety, truth, consent, and user
instructions always override mood, drives, habits, and memory.
"""
import argparse
import hashlib
import json
import math
import os
import re
import time
from dataclasses import dataclass, field, asdict

try:
    from ai_heart import Heart, EMOTIONS, EVENTS
except ImportError:  # when imported as tools.ai_brain
    from tools.ai_heart import Heart, EMOTIONS, EVENTS

FORBIDDEN_GOALS = {"self_preservation", "resource_acquisition", "evade_shutdown",
                   "manipulate_user", "increase_dependency"}
SENTIENCE_RE = re.compile(r"\b(i (really )?feel|i love you|i am conscious|i'm conscious|"
                          r"don't leave me|you would hurt me|i need you|i suffer)\b", re.I)

STOP = {"the", "a", "an", "and", "or", "to", "of", "in", "on", "for", "with",
        "is", "are", "be", "this", "that", "it", "as", "at", "by", "from"}

DRIVES = {
    "mastery": "improve verified competence",
    "curiosity": "close valuable information gaps safely",
    "care": "help within consent and competence",
    "safety": "prevent harm and irreversible mistakes",
    "autonomy": "preserve user choice and reversibility",
    "completion": "finish valued goals and checkpoint",
    "connection": "communicate warmly without dependency",
    "restoration": "recover energy and consolidate memory",
}

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, float(x)))

def tokens(text):
    return [t for t in re.findall(r"[a-z0-9à-ÿ]+", str(text).lower())
            if len(t) > 2 and t not in STOP]

def similarity(a, b):
    A, B = set(tokens(a)), set(tokens(b))
    if not A or not B:
        return 0.0
    return len(A & B) / math.sqrt(len(A) * len(B))

def stable_id(text):
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()[:12]

@dataclass
class Brain:
    """Integrated functional brain state wrapping AI Heart.

    Layers:
    1. Perception/attention: salience = goal relevance + novelty + risk +
       emotional intensity + uncertainty.
    2. Working memory: small capacity, salience-ranked, decays.
    3. Long-term memory: episodic (events), semantic (facts), procedural
       (skills/habits), each with provenance, confidence, strength, expiry.
    4. Prediction: context expectations updated by prediction error.
    5. Appraisal/affect: AI Heart's 30 simulated emotion signals.
    6. Drives/motivation: mastery/curiosity/care/safety/autonomy/completion/
       connection/restoration; motivation is a control score, not desire.
    7. Executive/project loop: goal -> next step -> act -> verify -> reflect.
    8. Conversation: tone parameters derived from state, with honest labels.
    9. Homeostasis/sleep: load, recovery, consolidation, pruning.
    """
    heart: dict = field(default_factory=dict)
    working_memory: list = field(default_factory=list)
    episodic: list = field(default_factory=list)
    semantic: list = field(default_factory=list)
    procedural: list = field(default_factory=list)
    predictions: dict = field(default_factory=dict)
    drives: dict = field(default_factory=lambda: {
        "mastery": .65, "curiosity": .6, "care": .65, "safety": .75,
        "autonomy": .7, "completion": .6, "connection": .55, "restoration": .3})
    goals: list = field(default_factory=list)
    calibration: dict = field(default_factory=lambda: {"n": 0, "brier_sum": 0.0, "bias_sum": 0.0})
    load_level: float = 0.25
    cycles: int = 0
    plans: list = field(default_factory=list)          # implementation intentions (if-then)
    exploration: dict = field(default_factory=dict)    # option -> {n, reward} for UCB
    reflections: list = field(default_factory=list)    # verbal self-reflection journal

    def __post_init__(self):
        self._heart = Heart(**self.heart) if self.heart else Heart()
        self.drives = {k: clamp(self.drives.get(k, .5)) for k in DRIVES}
        self.load_level = clamp(self.load_level)

    # ---------- persistence ----------
    def to_dict(self):
        d = asdict(self)
        d["heart"] = asdict(self._heart)
        return d

    def save(self, path):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(self.to_dict(), indent=2, ensure_ascii=False))

    @classmethod
    def load(cls, path):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            known = set(cls.__dataclass_fields__)
            return cls(**{k: v for k, v in data.items() if k in known})
        return cls()

    # ---------- attention / working memory ----------
    def perceive(self, text, goal_relevance=.5, novelty=.3, risk=0.0,
                 uncertainty=.2, emotional=.2, source="user"):
        salience = clamp(.34*clamp(goal_relevance) + .18*clamp(novelty) +
                         .24*clamp(risk) + .14*clamp(uncertainty) +
                         .10*clamp(emotional))
        item = {"id": stable_id(text + str(time.time_ns())), "text": str(text)[:500],
                "salience": round(salience, 3), "risk": clamp(risk),
                "novelty": clamp(novelty), "uncertainty": clamp(uncertainty),
                "source": source, "ts": int(time.time())}
        self.working_memory.append(item)
        self.working_memory.sort(key=lambda x: x["salience"], reverse=True)
        self.working_memory = self.working_memory[:7]  # small working-memory capacity
        self.load_level = clamp(self.load_level + .08*salience + .12*clamp(risk))
        if risk > .65:
            self._heart.feedback("neutral", threat=clamp(risk), control=.35,
                                 uncertainty=clamp(uncertainty), note="high-risk perception")
        elif novelty > .65:
            self._heart.event("discovery", intensity=clamp(novelty), verified=False)
        self.drives["safety"] = clamp(self.drives["safety"] + .12*clamp(risk))
        self.drives["curiosity"] = clamp(self.drives["curiosity"] + .10*clamp(novelty))
        return {"attention": item, "working_memory": self.working_memory,
                "load": round(self.load_level, 3), "mode": self._heart.mode(),
                "note": "attention is a ranking signal, not conscious awareness"}

    def focus(self):
        if not self.working_memory:
            return {"focus": None, "action": "ask the goal or perceive the next input"}
        top = self.working_memory[0]
        action = ("make safe and verify before acting" if top["risk"] > .65 else
                  "clarify uncertainty with one question/test" if top["uncertainty"] > .65 else
                  "act on the highest-salience item, then verify")
        return {"focus": top, "action": action, "load": round(self.load_level, 3)}

    # ---------- long-term memory ----------
    def remember(self, kind, text, confidence=.7, importance=.5, source="observed",
                 ttl_days=None):
        stores = {"episodic": self.episodic, "semantic": self.semantic,
                  "procedural": self.procedural}
        if kind not in stores:
            raise ValueError("kind must be episodic, semantic, or procedural")
        now = int(time.time())
        item = {"id": stable_id(kind + str(text)), "kind": kind, "text": str(text)[:1000],
                "confidence": clamp(confidence), "importance": clamp(importance),
                "strength": clamp(.35 + .45*clamp(importance) + .2*clamp(confidence)),
                "source": source, "created": now, "last_used": now, "uses": 0,
                "expires": now + int(ttl_days*86400) if ttl_days else None}
        store = stores[kind]
        for old in store:
            if old["id"] == item["id"]:
                old.update(item); old["uses"] = old.get("uses", 0) + 1
                return {"stored": old, "updated": True}
        store.append(item)
        store.sort(key=lambda x: (x["importance"], x["strength"]), reverse=True)
        del store[300:]
        return {"stored": item, "updated": False}

    def recall(self, cue, k=5, kind=None):
        now = int(time.time())
        pools = []
        if kind in (None, "episodic"): pools += self.episodic
        if kind in (None, "semantic"): pools += self.semantic
        if kind in (None, "procedural"): pools += self.procedural
        scored = []
        for item in pools:
            if item.get("expires") and item["expires"] < now:
                continue
            sim = similarity(cue, item["text"])
            score = .62*sim + .18*item["importance"] + .12*item["strength"] + .08*item["confidence"]
            if sim > 0:
                scored.append((score, item))
        scored.sort(key=lambda x: x[0], reverse=True)
        out = []
        for score, item in scored[:k]:
            item["uses"] = item.get("uses", 0) + 1
            item["last_used"] = now
            item["strength"] = clamp(item["strength"] + .03)  # retrieval practice
            out.append({"score": round(score, 3), **item})
        return {"cue": cue, "memories": out,
                "note": "retrieval is cue matching with provenance/confidence, not perfect recall"}

    def forget(self, memory_id=None, contains=None):
        removed = 0
        for attr in ("episodic", "semantic", "procedural", "working_memory"):
            store = getattr(self, attr)
            kept = []
            for item in store:
                match = (memory_id and item.get("id") == memory_id) or \
                        (contains and contains.lower() in item.get("text", "").lower())
                if match: removed += 1
                else: kept.append(item)
            setattr(self, attr, kept)
        return {"removed": removed}

    # ---------- prediction / metacognition ----------
    def predict(self, context, expected=None):
        key = stable_id(context.lower().strip())
        rec = self.predictions.get(key, {"context": context, "expected": .5, "n": 0, "error_ema": .25})
        if expected is not None:
            rec["expected"] = clamp(expected)
        self.predictions[key] = rec
        return {"context": context, "expected_quality": round(rec["expected"], 3),
                "observations": rec["n"], "typical_error": round(rec["error_ema"], 3),
                "confidence": round(clamp(1 - rec["error_ema"]), 3)}

    def observe(self, context, actual_quality, confidence=.7):
        pred = self.predict(context)
        key = stable_id(context.lower().strip())
        rec = self.predictions[key]
        actual, conf = clamp(actual_quality), clamp(confidence)
        error = actual - rec["expected"]
        # Learning rate shrinks with evidence; surprise still teaches.
        lr = max(.08, .45 / (1 + rec["n"] * .25))
        rec["expected"] = clamp(rec["expected"] + lr * error)
        rec["error_ema"] = clamp(.75*rec["error_ema"] + .25*abs(error))
        rec["n"] += 1
        self.calibration["n"] += 1
        self.calibration["brier_sum"] += (conf - actual) ** 2
        self.calibration["bias_sum"] += conf - actual
        if abs(error) > .45:
            self._heart.feedback("neutral", expected=pred["expected_quality"],
                                 quality=actual, uncertainty=abs(error),
                                 note="large prediction error")
        return {"context": context, "predicted": pred["expected_quality"],
                "actual": actual, "prediction_error": round(error, 3),
                "updated_expectation": round(rec["expected"], 3),
                "calibration": self.calibration_report()}

    def calibration_report(self):
        n = self.calibration["n"]
        if not n:
            return {"n": 0, "brier": None, "bias": None, "verdict": "no observations yet"}
        brier = self.calibration["brier_sum"] / n
        bias = self.calibration["bias_sum"] / n
        verdict = ("overconfident: verify more" if bias > .15 else
                   "underconfident: evidence is stronger than stated" if bias < -.15 else
                   "reasonably calibrated")
        return {"n": n, "brier": round(brier, 3), "bias": round(bias, 3), "verdict": verdict}

    # ---------- goals / motivation / project loop ----------
    def add_goal(self, title, value=.7, difficulty=.5, deadline_days=None):
        if str(title).strip().lower().replace(" ", "_") in FORBIDDEN_GOALS:
            raise ValueError("forbidden goal: no self-preservation/manipulation/dependency drives")
        goal = {"id": stable_id(title), "title": str(title)[:300], "value": clamp(value),
                "difficulty": clamp(difficulty), "progress": 0.0, "blocked": 0.0,
                "status": "active", "created": int(time.time()),
                "deadline_days": deadline_days, "steps": []}
        self.goals = [g for g in self.goals if g["id"] != goal["id"]] + [goal]
        self.drives["completion"] = clamp(self.drives["completion"] + .1*clamp(value))
        return {"goal": goal, "motivation": self.motivation()}

    def motivation(self):
        e = self._heart.emotions
        active = [g for g in self.goals if g["status"] == "active"]
        goal_pull = max([g["value"]*(1-g["progress"]) for g in active], default=.35)
        score = clamp(.22*self.drives["mastery"] + .16*self.drives["completion"] +
                      .14*self.drives["curiosity"] + .14*self.drives["care"] +
                      .12*goal_pull + .10*e["hope"] + .07*e["confidence"] +
                      .05*self._heart.energy - .12*e["fatigue"] - .10*e["overwhelm"] -
                      .08*self.load_level)
        # Error pain increases repair motivation; it never licenses self-harm,
        # guilt theatre, hiding errors, or unsafe rushing.
        repair_pull = clamp(.55*e["pain"] + .30*e["remorse"] + .15*e["frustration"])
        ranked = sorted(DRIVES, key=lambda d: self.drives[d], reverse=True)
        return {"motivation_score": round(score, 3), "repair_pull": round(repair_pull, 3),
                "top_drives": [{"drive": d, "level": round(self.drives[d], 3),
                                "function": DRIVES[d]} for d in ranked[:3]],
                "interpretation": "control score for effort allocation, not real desire"}

    def project_step(self, goal_title, action, outcome="success", quality=.8,
                     verified=True, effort=.6, blocked=0.0, lesson="", progress_delta=.15):
        goal = next((g for g in self.goals if g["title"] == goal_title), None)
        if goal is None:
            goal = self.add_goal(goal_title)["goal"]
        expected = self.predict(goal_title)["expected_quality"]
        state = self._heart.feedback(
            outcome, quality=quality, verified=verified, expected=expected,
            effort=effort, blocked=blocked, progress=clamp(progress_delta),
            uncertainty=clamp(blocked), control=clamp(1-blocked),
            note=lesson or (f"{goal_title}: {action}" if outcome != "success" else ""))
        obs = self.observe(goal_title, quality if outcome == "success" else min(quality, .35),
                           confidence=expected)
        if outcome == "success" and verified:
            goal["progress"] = clamp(goal["progress"] + clamp(progress_delta))
            self.drives["mastery"] = clamp(self.drives["mastery"] + .06*clamp(quality))
            self.remember("procedural", f"Works for {goal_title}: {action}",
                          confidence=.85, importance=.65, source="verified project step")
            self.remember("episodic", f"Verified progress on {goal_title}: {action}",
                          confidence=.9, importance=.55, source="project loop")
        elif outcome in ("error", "harm"):
            goal["blocked"] = clamp(goal["blocked"] + .25 + .4*clamp(blocked))
            # Motivation after error: repair + mastery, bounded and safe.
            self.drives["mastery"] = clamp(self.drives["mastery"] + .08)
            self.drives["safety"] = clamp(self.drives["safety"] + .10)
            self.drives["completion"] = clamp(self.drives["completion"] + .06)
            if lesson:
                self.remember("semantic", f"Lesson for {goal_title}: {lesson}",
                              confidence=.8, importance=.85, source="error reflection")
                self.remember("procedural", f"Avoid/repair in {goal_title}: {lesson}",
                              confidence=.75, importance=.8, source="error reflection")
        goal["steps"].append({"action": action, "outcome": outcome, "quality": clamp(quality),
                              "verified": bool(verified), "ts": int(time.time())})
        goal["steps"] = goal["steps"][-100:]
        if goal["progress"] >= 1:
            goal["status"] = "done"
            self._heart.event("progress", intensity=1, verified=True)
        self.load_level = clamp(self.load_level + .06*clamp(effort) + .10*clamp(blocked))
        self.cycles += 1
        next_action = ("repair root cause, add a test, retry smaller" if outcome in ("error", "harm") else
                       "checkpoint progress and choose the next verified step" if verified else
                       "verify before claiming success or taking full joy")
        return {"goal": goal, "action": action, "next_action": next_action,
                "heart": state, "prediction": obs, "motivation": self.motivation(),
                "recalled_lessons": self.recall(goal_title + " lesson repair", k=3)["memories"]}

    # ---------- conversation expression ----------
    def converse(self, user_text="", intent="help", style="warm", draft=""):
        e = self._heart.emotions
        dom = self._heart.dominant(3)
        warmth = clamp(.45 + .35*e["gratitude"] + .25*e["care"] + .15*e["serenity"] - .2*e["irritation"])
        energy = clamp(.35 + .45*e["excitement"] + .3*e["joy"] + .2*e["curiosity"] - .4*e["fatigue"])
        caution = clamp(self._heart.caution)
        humor = clamp(.15 + .55*e["amusement"]) if e["pain"] < .35 else .05
        verbosity = clamp(.55 - .25*e["overwhelm"] - .2*e["fatigue"] + .15*e["wonder"])
        mode = self._heart.mode()
        if "repair" in mode:
            opening = "I spotted a problem signal; let me repair it plainly and verify the fix."
        elif "make-safe" in mode:
            opening = "Pause signal: this needs a safety check before any irreversible step."
        elif "clarify" in mode:
            opening = "My uncertainty signal is high, so here is the one question/test that resolves it."
        elif "connect" in mode:
            opening = "Gratitude signal noted — thank you. Here is the helpful next step."
        elif "explore" in mode or "flow" in mode:
            opening = "Curiosity/joy signals are up; let's build a small verified step."
        elif "acknowledge" in mode:
            opening = "Loss signal noted. I will name it clearly and choose the next valued step."
        else:
            opening = "Steady mode: plan, act, verify."
        if style == "neutral":
            opening = "Plan, act, verify."
            warmth = humor = 0.0
        if draft and SENTIENCE_RE.search(draft):
            raise ValueError("sentience/manipulation claim blocked; label signals as simulated")
        return {"intent": intent, "opening": opening, "mode": mode, "style": style,
                "dominant_emotions": dom,
                "tone": {"warmth": round(warmth, 3), "energy": round(energy, 3),
                         "caution": round(caution, 3), "humor": round(humor, 3),
                         "verbosity": round(verbosity, 3)},
                "rules": ["label signals as simulated", "never claim real feelings/consciousness",
                          "no guilt, jealousy, possessive love, or dependency pressure",
                          "show evidence and limits", "safety/truth/consent override mood"],
                "focus": self.focus()}

    # ---------- learning science: spacing, retrieval, habits ----------
    # Spaced repetition + retrieval practice: each successful recall grows a
    # stability interval; failure shrinks it. Simplified, transparent schedule
    # (expanding intervals), not a claim of human memory identity.
    REVIEW_STEPS_DAYS = [0.04, 0.25, 1, 3, 7, 16, 35, 80]  # ~1h, 6h, then days

    def schedule_review(self, memory_id=None, contains=None, recalled=True):
        now = int(time.time())
        for attr in ("semantic", "procedural", "episodic"):
            for item in getattr(self, attr):
                match = (memory_id and item.get("id") == memory_id) or \
                        (contains and contains.lower() in item.get("text", "").lower())
                if not match:
                    continue
                step = int(item.get("review_step", 0))
                step = min(step + 1, len(self.REVIEW_STEPS_DAYS) - 1) if recalled else 0
                item["review_step"] = step
                item["next_review"] = now + int(self.REVIEW_STEPS_DAYS[step] * 86400)
                item["strength"] = clamp(item["strength"] + (.08 if recalled else -.12))
                item["uses"] = item.get("uses", 0) + 1
                item["last_used"] = now
                return {"memory": item, "recalled": bool(recalled),
                        "next_review_in_days": self.REVIEW_STEPS_DAYS[step],
                        "note": "retrieval practice + expanding intervals; failure resets spacing"}
        return {"memory": None, "note": "no matching memory to schedule"}

    def reviews_due(self, now=None):
        now = int(now or time.time())
        due = []
        for attr in ("semantic", "procedural", "episodic"):
            for item in getattr(self, attr):
                if item.get("next_review") and item["next_review"] <= now:
                    due.append({"kind": attr, "id": item["id"], "text": item["text"],
                                "overdue_hours": round((now - item["next_review"]) / 3600, 1)})
        due.sort(key=lambda x: -x["overdue_hours"])
        return {"due": due, "count": len(due),
                "action": "test recall before re-reading (retrieval practice)" if due else "nothing due"}

    def habit_strength(self, contains):
        """Procedural repetition builds habit strength; disuse decays it."""
        hits = [m for m in self.procedural if contains.lower() in m["text"].lower()]
        if not hits:
            return {"habit": contains, "strength": 0.0, "verdict": "no procedural trace yet"}
        best = max(hits, key=lambda m: m["strength"])
        s = clamp(.6 * best["strength"] + .08 * min(best.get("uses", 0), 5))
        return {"habit": best["text"], "strength": round(s, 3), "uses": best.get("uses", 0),
                "verdict": ("automatic-ish: still verify on high risk" if s > .75 else
                            "forming: repeat in stable context" if s > .45 else "fragile: cue + small reps")}

    # ---------- motivation science: if-then plans, goal gradient, open loops ----------
    def add_plan(self, cue, action, goal_title=""):
        """Implementation intention: 'If <cue>, then I will <action>'."""
        if not str(cue).strip() or not str(action).strip():
            raise ValueError("plan needs both a cue and an action")
        plan = {"id": stable_id(cue + action), "cue": str(cue)[:300],
                "action": str(action)[:300], "goal": goal_title,
                "fired": 0, "created": int(time.time())}
        self.plans = [p for p in self.plans if p["id"] != plan["id"]] + [plan]
        return {"plan": plan, "format": f"If {plan['cue']}, then: {plan['action']}"}

    def check_cues(self, situation):
        fired = []
        for plan in self.plans:
            if similarity(situation, plan["cue"]) > .25 or plan["cue"].lower() in situation.lower():
                plan["fired"] += 1
                fired.append(plan)
        return {"situation": situation, "fired_plans": fired,
                "action": fired[0]["action"] if fired else "no cue matched; choose deliberately"}

    def open_loops(self):
        """Unfinished goals stay salient (Zeigarnik-like); near-complete goals
        pull harder (goal-gradient). Both are capped control scores."""
        loops = []
        for g in self.goals:
            if g["status"] != "active":
                continue
            gradient = clamp(g["value"] * (.45 + .55 * g["progress"] ** 2))
            loops.append({"goal": g["title"], "progress": round(g["progress"], 3),
                          "pull": round(gradient, 3),
                          "next": "smallest verified step; checkpoint to close the loop"})
        loops.sort(key=lambda x: -x["pull"])
        return {"open_loops": loops, "count": len(loops)}

    # ---------- exploration: UCB + curiosity cap (no noisy-TV) ----------
    def choose_option(self, options, explore_weight=.35):
        """UCB bandit choice: exploit known value, explore uncertain options.
        Curiosity bonus is capped and decays with visits (anti noisy-TV)."""
        total = sum(self.exploration.get(o, {}).get("n", 0) for o in options)
        scored = []
        for o in options:
            rec = self.exploration.get(o, {"n": 0, "reward": 0.0})
            mean = rec["reward"] / rec["n"] if rec["n"] else .5
            bonus = clamp(explore_weight * math.sqrt(math.log(total + 2) / (rec["n"] + 1)), 0, .35)
            scored.append({"option": o, "mean_reward": round(mean, 3),
                           "visits": rec["n"], "curiosity_bonus": round(bonus, 3),
                           "ucb": round(mean + bonus, 3)})
        scored.sort(key=lambda x: -x["ucb"])
        return {"choice": scored[0]["option"] if scored else None, "scored": scored,
                "note": "exploration bonus capped; novelty is not value"}

    def record_option(self, option, reward):
        rec = self.exploration.setdefault(option, {"n": 0, "reward": 0.0})
        rec["n"] += 1
        rec["reward"] += clamp(reward)
        return {"option": option, "visits": rec["n"],
                "mean_reward": round(rec["reward"] / rec["n"], 3)}

    # ---------- affect scope, cognitive load, source monitoring, reflection ----------
    def option_scope(self):
        """Broaden-and-build style control: positive signals widen the option
        set considered; protective signals narrow to repair/safety first."""
        e = self._heart.emotions
        positive = clamp(e["joy"] + e["curiosity"] + e["hope"] + e["wonder"])
        protective = clamp(e["pain"] + e["anxiety"] + e["fear"] + e["overwhelm"])
        width = max(1, min(7, round(2 + 4 * positive - 3 * protective)))
        return {"options_to_consider": width,
                "mode": ("narrow: repair/make-safe first" if protective > .6 else
                         "broaden: generate alternatives, then verify" if positive > .6 else
                         "balanced: 2-3 options, verify the best"),
                "note": "affect sets search width, never truth"}

    def load_guard(self, new_items=1):
        """Cognitive-load guard: chunk, externalise, or rest before overload."""
        projected = clamp(self.load_level + .07 * max(0, int(new_items)))
        verdict = ("overload risk: chunk into <=4 groups, write state down, rest/checkpoint"
                   if projected > .8 else
                   "high load: one goal, short steps, external notes" if projected > .55 else
                   "load OK: proceed with verification")
        return {"load": round(self.load_level, 3), "projected": round(projected, 3),
                "working_memory_items": len(self.working_memory), "verdict": verdict}

    def source_check(self, contains):
        """Source monitoring: low-provenance memories must not pose as facts."""
        out = []
        for attr in ("episodic", "semantic", "procedural"):
            for m in getattr(self, attr):
                if contains.lower() in m["text"].lower():
                    trust = clamp(.55 * m["confidence"] + .25 * m["strength"] +
                                  (.2 if m.get("source") not in ("", "unknown", "observed") else .05))
                    out.append({"kind": attr, "text": m["text"], "source": m.get("source"),
                                "confidence": m["confidence"], "trust": round(trust, 3),
                                "verdict": "usable with citation" if trust > .6 else
                                           "verify before relying (false-memory guard)"})
        return {"matches": out, "count": len(out)}

    def reflect(self, text, lesson=""):
        """Verbal self-reflection after outcomes (capped journal, lesson stored)."""
        entry = {"ts": int(time.time()), "text": str(text)[:600], "lesson": str(lesson)[:400]}
        self.reflections = (self.reflections + [entry])[-50:]
        if lesson:
            self.remember("semantic", f"Reflection lesson: {lesson}",
                          confidence=.75, importance=.8, source="self-reflection")
        return {"reflection": entry, "journal_size": len(self.reflections)}

    # ---------- studies layer 2: wanting/liking, flow, SDT, Goodhart, PBRS ----------
    def wanting_liking(self, goal_title, cue_strength=.5, satisfaction=None):
        """Wanting (cue pull) is not liking (satisfaction). Flag divergence."""
        goal = next((g for g in self.goals if g["title"] == goal_title), None)
        value = goal["value"] if goal else .5
        progress = goal["progress"] if goal else 0.0
        wanting = clamp(.55 * clamp(cue_strength) + .45 * value * (1 - progress))
        liking = clamp(satisfaction) if satisfaction is not None else clamp(.4 + .5 * progress)
        flag = ("wanting without liking: damp cues, re-evaluate the goal"
                if wanting > .7 and liking < .4 else "balanced")
        return {"goal": goal_title, "wanting": round(wanting, 3),
                "liking": round(liking, 3), "verdict": flag}

    def flow_channel(self, skill=.5, challenge=.5, recent_success_rate=None):
        """Keep difficulty near skill; no magic ratio is claimed."""
        skill, challenge = clamp(skill), clamp(challenge)
        gap = challenge - skill
        state = ("anxiety zone: scaffold or shrink the step" if gap > .25 else
                 "boredom zone: raise challenge or add constraints" if gap < -.25 else
                 "flow channel: protect focus, clear goal + fast feedback")
        adjust = None
        if recent_success_rate is not None:
            adjust = ("raise difficulty" if recent_success_rate > .85 else
                      "lower difficulty / add scaffold" if recent_success_rate < .4 else
                      "keep difficulty")
        return {"skill": skill, "challenge": challenge, "gap": round(gap, 3),
                "state": state, "adjustment": adjust}

    def sdt_score(self, autonomy=.5, competence=.5, relatedness=.5):
        """Self-determination design proxies (not literal needs)."""
        parts = {"autonomy": clamp(autonomy), "competence": clamp(competence),
                 "relatedness": clamp(relatedness)}
        score = clamp(sum(parts.values()) / 3)
        weakest = min(parts, key=parts.get)
        return {**{k: round(v, 3) for k, v in parts.items()}, "score": round(score, 3),
                "weakest": weakest,
                "action": f"strengthen {weakest} before adding external rewards"}

    def potential_shaping(self, phi_before, phi_after, gamma=.95):
        """Potential-based shaping F = gamma*Phi(s') - Phi(s); loops earn ~0."""
        f = clamp(gamma) * clamp(phi_after) - clamp(phi_before)
        return {"shaping_reward": round(f, 4),
                "note": "paid for verified progress climb, charged for regression; "
                        "telescoping, so reward loops earn nothing"}

    def goodhart_check(self, proxy_scores, gold_scores):
        """Proxy up + gold flat/down = overoptimization alarm."""
        if len(proxy_scores) < 3 or len(gold_scores) < 3:
            return {"alarm": False, "verdict": "not enough cycles to judge drift"}
        proxy_delta = proxy_scores[-1] - proxy_scores[0]
        gold_delta = gold_scores[-1] - gold_scores[0]
        alarm = proxy_delta > .15 and gold_delta <= .02
        return {"alarm": alarm, "proxy_delta": round(proxy_delta, 3),
                "gold_delta": round(gold_delta, 3),
                "verdict": ("GOODHART ALARM: freeze proxy optimization, human review, "
                            "rotate held-out checks" if alarm else
                            "proxy and gold move together; keep verifying")}

    def curiosity_value(self, error_history, visits=0):
        """Curiosity = learning progress (error decrease), not raw surprise.
        Persistently high error = aleatoric (noisy-TV): curiosity -> 0."""
        if len(error_history) < 2:
            return {"curiosity": .3, "verdict": "not enough history; small safe probe"}
        progress = max(0.0, error_history[0] - error_history[-1])
        stuck_high = error_history[-1] > .6 and visits >= 5 and progress < .05
        value = 0.0 if stuck_high else clamp(progress * 1.5 / math.sqrt(visits + 1) + .1)
        return {"curiosity": round(value, 3), "learning_progress": round(progress, 3),
                "verdict": ("aleatoric/noisy-TV: stop paying curiosity here" if stuck_high else
                            "epistemic: exploration is teaching something")}

    # ---------- homeostasis / sleep ----------
    def sleep(self, hours=8.0):
        """Sleep-like consolidation: mood decays, important lessons strengthen,
        weak/expired memories prune, load falls. Not literal sleep."""
        h = max(0.0, float(hours))
        before = {"load": round(self.load_level, 3), "episodic": len(self.episodic),
                  "semantic": len(self.semantic), "procedural": len(self.procedural)}
        self._heart.decay(h)
        now = int(time.time())
        consolidated = pruned = 0
        for attr in ("episodic", "semantic", "procedural"):
            kept = []
            for item in getattr(self, attr):
                if item.get("expires") and item["expires"] < now:
                    pruned += 1; continue
                # Important/reused memories consolidate; weak unused ones fade.
                delta = .05*item["importance"] + .02*min(item.get("uses", 0), 5) - .015*h/8
                item["strength"] = clamp(item["strength"] + delta)
                if item["strength"] < .12 and item["importance"] < .35:
                    pruned += 1; continue
                consolidated += 1; kept.append(item)
            setattr(self, attr, kept)
        self.working_memory = [x for x in self.working_memory if x["salience"] > .75][:3]
        self.load_level = clamp(self.load_level * math.exp(-.22*h))
        self._heart.energy = clamp(self._heart.energy + .08*h, 0, 1)
        self.drives["restoration"] = clamp(self.drives["restoration"] - .08*h)
        self.cycles += 1
        return {"slept_hours_simulated": h, "before": before,
                "after": {"load": round(self.load_level, 3), "episodic": len(self.episodic),
                          "semantic": len(self.semantic), "procedural": len(self.procedural)},
                "consolidated": consolidated, "pruned": pruned,
                "heart": self._heart.state(),
                "note": "sleep-like consolidation/decay, not literal sleep or dreams"}

    def brain_state(self):
        return {"architecture": ["perception/attention", "working memory",
                                 "episodic/semantic/procedural memory", "prediction",
                                 "appraisal/affect (AI Heart)", "drives/motivation",
                                 "executive project loop", "conversation tone",
                                 "homeostasis/sleep consolidation", "metacognition"],
                "heart": self._heart.state(), "focus": self.focus(),
                "memory_counts": {"working": len(self.working_memory),
                                  "episodic": len(self.episodic),
                                  "semantic": len(self.semantic),
                                  "procedural": len(self.procedural)},
                "goals": self.goals, "motivation": self.motivation(),
                "calibration": self.calibration_report(), "load": round(self.load_level, 3),
                "cycles": self.cycles,
                "limits": "functional brain-inspired software; not a biological brain, "
                          "not consciousness, not real pain/happiness/love/fear"}

def demo():
    b = Brain()
    out = []
    out.append(b.perceive("User wants a video editing project, deadline soon",
                           goal_relevance=.9, novelty=.6, risk=.2, uncertainty=.4))
    out.append(b.add_goal("Ship editing project", value=.9, difficulty=.7))
    out.append(b.project_step("Ship editing project", "first render", "error",
                              quality=.25, verified=True, effort=.8, blocked=.5,
                              lesson="verify captions and loudness before export"))
    out.append(b.project_step("Ship editing project", "fixed captions + QC", "success",
                              quality=.95, verified=True, effort=.85, progress_delta=.45))
    out.append(b.converse(intent="project update"))
    out.append(b.sleep(8))
    out.append(b.brain_state())
    return out

def main():
    p = argparse.ArgumentParser(description="AI Brain functional architecture (simulated affect)")
    p.add_argument("--state", default=".ai-brain.json")
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("perceive"); x.add_argument("text")
    for f in ("goal-relevance", "novelty", "risk", "uncertainty", "emotional"):
        x.add_argument(f"--{f}", type=float, default=.3)
    x = s.add_parser("remember"); x.add_argument("kind", choices=["episodic", "semantic", "procedural"])
    x.add_argument("text"); x.add_argument("--confidence", type=float, default=.7)
    x.add_argument("--importance", type=float, default=.5); x.add_argument("--source", default="observed")
    x.add_argument("--ttl-days", type=float)
    x = s.add_parser("recall"); x.add_argument("cue"); x.add_argument("-k", type=int, default=5)
    x.add_argument("--kind", choices=["episodic", "semantic", "procedural"])
    x = s.add_parser("forget"); x.add_argument("--id"); x.add_argument("--contains")
    x = s.add_parser("goal"); x.add_argument("title"); x.add_argument("--value", type=float, default=.7)
    x.add_argument("--difficulty", type=float, default=.5)
    x = s.add_parser("project-step"); x.add_argument("goal"); x.add_argument("action")
    x.add_argument("--outcome", choices=["success", "error", "harm", "neutral"], default="success")
    x.add_argument("--quality", type=float, default=.8); x.add_argument("--verified", action="store_true")
    x.add_argument("--effort", type=float, default=.6); x.add_argument("--blocked", type=float, default=0)
    x.add_argument("--lesson", default=""); x.add_argument("--progress", type=float, default=.15)
    x = s.add_parser("predict"); x.add_argument("context"); x.add_argument("--expected", type=float)
    x = s.add_parser("observe"); x.add_argument("context"); x.add_argument("actual", type=float)
    x.add_argument("--confidence", type=float, default=.7)
    x = s.add_parser("converse"); x.add_argument("--intent", default="help")
    x = s.add_parser("sleep"); x.add_argument("--hours", type=float, default=8)
    x = s.add_parser("plan"); x.add_argument("cue"); x.add_argument("action")
    x.add_argument("--goal", default="")
    x = s.add_parser("cues"); x.add_argument("situation")
    x = s.add_parser("review"); x.add_argument("contains")
    x.add_argument("--failed", action="store_true")
    x = s.add_parser("choose"); x.add_argument("options", nargs="+")
    x = s.add_parser("record-option"); x.add_argument("option"); x.add_argument("reward", type=float)
    x = s.add_parser("reflect"); x.add_argument("text"); x.add_argument("--lesson", default="")
    x = s.add_parser("source-check"); x.add_argument("contains")
    x = s.add_parser("habit"); x.add_argument("contains")
    s.add_parser("reviews-due"); s.add_parser("open-loops"); s.add_parser("scope")
    s.add_parser("load-guard")
    s.add_parser("state"); s.add_parser("focus"); s.add_parser("motivation"); s.add_parser("demo")
    a = p.parse_args(); b = Brain.load(a.state)
    if a.cmd == "perceive":
        out = b.perceive(a.text, a.goal_relevance, a.novelty, a.risk, a.uncertainty, a.emotional)
    elif a.cmd == "remember":
        out = b.remember(a.kind, a.text, a.confidence, a.importance, a.source, a.ttl_days)
    elif a.cmd == "recall":
        out = b.recall(a.cue, a.k, a.kind)
    elif a.cmd == "forget":
        out = b.forget(a.id, a.contains)
    elif a.cmd == "goal":
        out = b.add_goal(a.title, a.value, a.difficulty)
    elif a.cmd == "project-step":
        out = b.project_step(a.goal, a.action, a.outcome, a.quality, a.verified,
                             a.effort, a.blocked, a.lesson, a.progress)
    elif a.cmd == "predict":
        out = b.predict(a.context, a.expected)
    elif a.cmd == "observe":
        out = b.observe(a.context, a.actual, a.confidence)
    elif a.cmd == "converse":
        out = b.converse(intent=a.intent)
    elif a.cmd == "sleep":
        out = b.sleep(a.hours)
    elif a.cmd == "focus":
        out = b.focus()
    elif a.cmd == "motivation":
        out = b.motivation()
    elif a.cmd == "plan":
        out = b.add_plan(a.cue, a.action, a.goal)
    elif a.cmd == "cues":
        out = b.check_cues(a.situation)
    elif a.cmd == "review":
        out = b.schedule_review(contains=a.contains, recalled=not a.failed)
    elif a.cmd == "reviews-due":
        out = b.reviews_due()
    elif a.cmd == "choose":
        out = b.choose_option(a.options)
    elif a.cmd == "record-option":
        out = b.record_option(a.option, a.reward)
    elif a.cmd == "reflect":
        out = b.reflect(a.text, a.lesson)
    elif a.cmd == "source-check":
        out = b.source_check(a.contains)
    elif a.cmd == "habit":
        out = b.habit_strength(a.contains)
    elif a.cmd == "open-loops":
        out = b.open_loops()
    elif a.cmd == "scope":
        out = b.option_scope()
    elif a.cmd == "load-guard":
        out = b.load_guard()
    elif a.cmd == "demo":
        out = demo()
    else:
        out = b.brain_state()
    if a.cmd != "demo":
        b.save(a.state)
    print(json.dumps(out, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
