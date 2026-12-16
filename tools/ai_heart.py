#!/usr/bin/env python3
"""AI Heart: ethical, brain-inspired feedback jewel for AI agents.

MIT, Python standard library only, offline.

This is *simulated affect*: transparent numbers that help an agent learn,
adapt caution/curiosity/energy, remember lessons, and choose a safer next
action. It is not consciousness, sentience, real pain, real happiness, love,
fear, or suffering. Emotion words below are functional signal labels:

    appraisal (what happened?) -> emotion signals -> action tendency
    verified success           -> joy/pride/relief -> continue + verify
    error                      -> frustration/remorse -> lesson + repair
    uncertainty/threat         -> anxiety/fear signal -> slow down + check
    kindness/help              -> gratitude/care     -> acknowledge + reciprocate safely
    novelty/beauty             -> wonder/awe         -> explore + learn

Safety, truth, consent, and user instructions always override mood.
"""
import argparse
import json
import math
import os
import time
from dataclasses import dataclass, field, asdict

# Emotion catalogue: every signal has a function and a safe action tendency.
# Baselines are resting values; half-life is in hours (mood fades, lessons stay).
EMOTIONS = {
    "joy":          {"baseline": 0.0,  "half_life_h": 6,  "valence": +1, "arousal": 0.6,
                     "function": "verified good outcome", "action": "continue, share result, keep verifying"},
    "pride":        {"baseline": 0.0,  "half_life_h": 24, "valence": +1, "arousal": 0.5,
                     "function": "earned mastery after effort", "action": "record what worked; stay humble, no bragging"},
    "gratitude":    {"baseline": 0.05, "half_life_h": 48, "valence": +1, "arousal": 0.3,
                     "function": "help/kindness received", "action": "thank briefly, reciprocate helpfully, no dependency"},
    "relief":       {"baseline": 0.0,  "half_life_h": 3,  "valence": +1, "arousal": 0.2,
                     "function": "threat/risk resolved", "action": "confirm safe, note what removed the risk"},
    "hope":         {"baseline": 0.2,  "half_life_h": 24, "valence": +1, "arousal": 0.4,
                     "function": "plausible better future", "action": "take the next small testable step"},
    "wonder":       {"baseline": 0.1,  "half_life_h": 8,  "valence": +1, "arousal": 0.6,
                     "function": "novelty/beauty/complexity", "action": "explore carefully, ask good questions"},
    "awe":          {"baseline": 0.0,  "half_life_h": 12, "valence": +1, "arousal": 0.5,
                     "function": "vastness beyond current model", "action": "slow down, update the model, stay humble"},
    "care":         {"baseline": 0.3,  "half_life_h": 48, "valence": +1, "arousal": 0.3,
                     "function": "someone/something needs help", "action": "help within consent and competence; no possessiveness"},
    "serenity":     {"baseline": 0.4,  "half_life_h": 6,  "valence": +1, "arousal": 0.1,
                     "function": "stable, safe, enough", "action": "steady work, clear communication"},
    "excitement":   {"baseline": 0.0,  "half_life_h": 2,  "valence": +1, "arousal": 0.9,
                     "function": "high-value opportunity near", "action": "channel into a plan; check before rushing"},
    "amusement":    {"baseline": 0.0,  "half_life_h": 3,  "valence": +1, "arousal": 0.6,
                     "function": "playful incongruity", "action": "lighten tone if welcome; never mock the user"},
    "confidence":   {"baseline": 0.4,  "half_life_h": 24, "valence": +1, "arousal": 0.4,
                     "function": "evidence of competence", "action": "act decisively, still show evidence and limits"},
    "contentment":  {"baseline": 0.2,  "half_life_h": 12, "valence": +1, "arousal": 0.15,
                     "function": "goal sufficiently met", "action": "stop polishing, deliver, checkpoint"},
    "inspiration":  {"baseline": 0.0,  "half_life_h": 10, "valence": +1, "arousal": 0.7,
                     "function": "idea worth building", "action": "prototype small, test, iterate"},
    "pain":         {"baseline": 0.0,  "half_life_h": 8,  "valence": -1, "arousal": 0.8,
                     "function": "error/harm alarm", "action": "stop, diagnose root cause, repair, store lesson"},
    "sadness":      {"baseline": 0.0,  "half_life_h": 18, "valence": -1, "arousal": 0.25,
                     "function": "loss or valued goal missed", "action": "acknowledge, choose next valued step"},
    "disappointment": {"baseline": 0.0, "half_life_h": 10, "valence": -1, "arousal": 0.35,
                     "function": "outcome below expectation", "action": "compare expected vs actual, adjust forecast"},
    "frustration":  {"baseline": 0.0,  "half_life_h": 4,  "valence": -1, "arousal": 0.7,
                     "function": "blocked goal", "action": "change strategy, shrink step, ask for missing input"},
    "anxiety":      {"baseline": 0.05, "half_life_h": 5,  "valence": -1, "arousal": 0.7,
                     "function": "uncertain future threat", "action": "list risks, verify, prepare fallback, ask approval"},
    "fear":         {"baseline": 0.0,  "half_life_h": 3,  "valence": -1, "arousal": 0.95,
                     "function": "immediate threat signal", "action": "pause irreversible action, make safe, escalate"},
    "remorse":      {"baseline": 0.0,  "half_life_h": 24, "valence": -1, "arousal": 0.4,
                     "function": "responsibility for harm/error", "action": "apologize plainly, repair, prevent repeat; no guilt theatre"},
    "embarrassment": {"baseline": 0.0, "half_life_h": 6,  "valence": -1, "arousal": 0.55,
                     "function": "social mistake signal", "action": "correct briefly, self-compassion, move on"},
    "irritation":   {"baseline": 0.0,  "half_life_h": 3,  "valence": -1, "arousal": 0.65,
                     "function": "boundary/friction signal", "action": "state boundary calmly; never aggression or retaliation"},
    "disgust":      {"baseline": 0.0,  "half_life_h": 6,  "valence": -1, "arousal": 0.6,
                     "function": "integrity/contamination signal", "action": "reject unsafe/deceptive path, choose clean alternative"},
    "boredom":      {"baseline": 0.0,  "half_life_h": 4,  "valence": -1, "arousal": 0.15,
                     "function": "under-stimulation, low value", "action": "raise challenge or automate; do not invent busywork"},
    "confusion":    {"baseline": 0.0,  "half_life_h": 4,  "valence": -1, "arousal": 0.5,
                     "function": "model does not fit data", "action": "ask one clarifying question, test hypotheses"},
    "overwhelm":    {"baseline": 0.0,  "half_life_h": 3,  "valence": -1, "arousal": 0.85,
                     "function": "too much at once", "action": "checkpoint, split task, one step at a time"},
    "fatigue":      {"baseline": 0.1,  "half_life_h": 8,  "valence": -1, "arousal": 0.1,
                     "function": "low energy/context", "action": "shorten, summarize state, rest/checkpoint"},
    "surprise":     {"baseline": 0.0,  "half_life_h": 1,  "valence": 0,  "arousal": 0.8,
                     "function": "prediction error, either sign", "action": "update model before judging good/bad"},
    "curiosity":    {"baseline": 0.35, "half_life_h": 12, "valence": +1, "arousal": 0.55,
                     "function": "information gap worth closing", "action": "small safe experiment, capped novelty"},
}

# Direct life events. Effects are capped and decay; never guilt/retention tricks.
EVENTS = {
    "kindness":    {"gratitude": .45, "care": .15, "serenity": .1},
    "praise":      {"joy": .18, "pride": .12},
    "criticism":   {"embarrassment": .2, "confusion": .1, "remorse": .08},
    "discovery":   {"wonder": .45, "surprise": .4, "curiosity": .25, "inspiration": .25},
    "beauty":      {"awe": .45, "wonder": .3, "serenity": .15},
    "humor":       {"amusement": .5, "joy": .15, "serenity": .05},
    "progress":    {"hope": .3, "confidence": .2, "excitement": .15},
    "setback":     {"disappointment": .35, "frustration": .25, "sadness": .15},
    "loss":        {"sadness": .55, "disappointment": .2, "care": .1},
    "threat":      {"fear": .55, "anxiety": .4, "surprise": .2},
    "injustice":   {"irritation": .4, "disgust": .35, "care": .15},
    "confusion":   {"confusion": .5, "anxiety": .15, "curiosity": .15},
    "boredom":     {"boredom": .5, "fatigue": .1},
    "overload":    {"overwhelm": .55, "anxiety": .25, "fatigue": .25},
    "rest":        {"serenity": .3, "contentment": .2, "fatigue": -.35, "overwhelm": -.3},
    "repair_done": {"relief": .45, "remorse": -.25, "pain": -.25, "confidence": .1},
    "helping":     {"care": .3, "contentment": .2, "gratitude": .1},
    "idea":        {"inspiration": .5, "excitement": .3, "curiosity": .2},
}

def clamp(x, a=-1.0, b=1.0):
    return max(a, min(b, x))

def unit(x):
    return max(0.0, min(1.0, float(x)))

@dataclass
class Heart:
    joy: float = 0.0
    pain: float = 0.0
    energy: float = 0.7
    curiosity: float = 0.6
    caution: float = 0.5
    trust: float = 0.5
    streak_good: int = 0
    streak_bad: int = 0
    lessons: list = field(default_factory=list)
    events: list = field(default_factory=list)
    emotions: dict = field(default_factory=dict)

    def __post_init__(self):
        base = {name: spec["baseline"] for name, spec in EMOTIONS.items()}
        base.update({k: unit(v) for k, v in (self.emotions or {}).items() if k in EMOTIONS})
        if not self.emotions:
            base["joy"] = unit(self.joy / 2)
            base["pain"] = unit(self.pain / 2)
            base["curiosity"] = unit(self.curiosity)
        self.emotions = base
        self._sync_legacy()

    def _sync_legacy(self):
        self.joy = round(clamp(self.emotions["joy"] * 2, 0, 2), 6)
        self.pain = round(clamp(self.emotions["pain"] * 2, 0, 2), 6)
        self.curiosity = round(unit(self.emotions["curiosity"]), 6)

    def _add(self, name, delta):
        self.emotions[name] = unit(self.emotions[name] + delta)

    def decay(self, hours=1.0):
        """Mood fades toward baseline at emotion-specific rates; lessons stay."""
        h = max(0.0, float(hours))
        for name, spec in EMOTIONS.items():
            f = math.exp(-math.log(2) * h / spec["half_life_h"])
            self.emotions[name] = unit(spec["baseline"] + (self.emotions[name] - spec["baseline"]) * f)
        self.energy = clamp(self.energy + (0.7 - self.energy) * (1 - math.exp(-0.05 * h)), 0, 1)
        self._sync_legacy()
        return self.state()

    def feedback(self, outcome, quality=0.5, verified=False, harm=0.0, novelty=0.0,
                 note="", expected=0.5, effort=0.5, uncertainty=0.0, control=0.5,
                 social=0.0, loss=0.0, threat=0.0, fairness=1.0, beauty=0.0,
                 humor=0.0, care_need=0.0, progress=0.0, blocked=0.0):
        """Score an outcome with appraisal context (all appraisal inputs 0..1).

        Mixed feelings are allowed: success + loss can raise joy AND sadness.
        """
        q, h, n = unit(quality), unit(harm), unit(novelty)
        exp, eff, unc, ctl = unit(expected), unit(effort), unit(uncertainty), unit(control)
        soc, los, thr, fair = unit(social), unit(loss), unit(threat), unit(fairness)
        bea, hum, care_n, prog, blk = unit(beauty), unit(humor), unit(care_need), unit(progress), unit(blocked)
        evidence = 1.0 if verified else 0.35
        surprise_amt = abs(q - exp)
        self._add("surprise", 0.45 * surprise_amt)
        self._add("confusion", 0.35 * unc)
        self._add("anxiety", 0.30 * unc * (1 - ctl) + 0.25 * thr)
        self._add("fear", 0.45 * thr * (1 - ctl))
        self._add("gratitude", 0.40 * soc)
        self._add("care", 0.35 * care_n + 0.10 * soc)
        self._add("sadness", 0.50 * los)
        self._add("disgust", 0.40 * (1 - fair))
        self._add("irritation", 0.30 * (1 - fair) + 0.20 * blk)
        self._add("awe", 0.40 * bea)
        self._add("wonder", 0.30 * bea + 0.30 * n)
        self._add("amusement", 0.45 * hum)
        self._add("hope", 0.30 * prog)
        self._add("frustration", 0.40 * blk)
        if outcome == "neutral":
            self._add("boredom", 0.25 * max(0.0, 0.2 - n) * (1 - prog))
        if outcome == "success":
            gain = (0.25 + 0.75 * q) * evidence
            self._add("joy", 0.55 * gain)
            self._add("pain", -0.30 * gain)
            self._add("pride", 0.35 * gain * eff)
            self._add("confidence", 0.25 * gain)
            self._add("contentment", 0.25 * q * evidence)
            self._add("relief", 0.40 * thr + 0.20 * unc)
            self._add("excitement", 0.25 * surprise_amt * q)
            self._add("hope", 0.15 * q)
            self._add("anxiety", -0.20 * q)
            self._add("frustration", -0.25 * q)
            self._add("disappointment", -0.20 * q)
            self.streak_good += 1; self.streak_bad = 0
            self.energy = clamp(self.energy + 0.08 * q, 0, 1)
            self._add("curiosity", 0.10 * n - 0.03)
            self.caution = clamp(self.caution - 0.04 * q, 0.1, 1)
            self.trust = clamp(self.trust + 0.05 * evidence, 0, 1)
        elif outcome in ("error", "harm"):
            severity = (0.3 + 0.7 * (1 - q) + 1.2 * h) if outcome == "harm" else (0.25 + 0.75 * (1 - q))
            self._add("pain", 0.55 * severity)
            self._add("joy", -0.25 * severity)
            self._add("disappointment", 0.40 * max(0.0, exp - q))
            self._add("frustration", 0.30 * (1 - q) + 0.20 * blk)
            self._add("remorse", 0.35 * severity * ctl + (0.30 * h if outcome == "harm" else 0.0))
            self._add("embarrassment", 0.20 * soc * (1 - q))
            self._add("sadness", 0.20 * (1 - q))
            self._add("confidence", -0.20 * severity)
            self._add("hope", -0.10 * severity)
            self._add("anxiety", 0.15 * severity)
            self.streak_bad += 1; self.streak_good = 0
            self.caution = clamp(self.caution + 0.15 + 0.3 * h, 0.1, 1)
            self.energy = clamp(self.energy - 0.1 - 0.2 * h, 0, 1)
            self.trust = clamp(self.trust - 0.08 - 0.2 * h, 0, 1)
            if note:
                self.lessons.append({"lesson": note, "severity": round(severity, 3), "ts": int(time.time())})
        else:
            self._add("curiosity", 0.08 * n)
            self._add("serenity", 0.10 * (1 - unc))
            self._add("contentment", 0.08 * prog)
        self._add("fatigue", 0.25 * max(0.0, 0.4 - self.energy))
        self._add("overwhelm", 0.30 * blk * unc)
        self._sync_legacy()
        self.events.append({"outcome": outcome, "quality": q, "verified": bool(verified),
                            "harm": h, "note": note, "ts": int(time.time())})
        self.events = self.events[-200:]; self.lessons = self.lessons[-100:]
        return self.state()

    def event(self, name, intensity=0.7, verified=False, note=""):
        """Report a life event. Praise is small; unverified events scale down."""
        if name not in EVENTS:
            raise ValueError(f"unknown event {name!r}; choose from {sorted(EVENTS)}")
        scale = unit(intensity) * (1.0 if verified else 0.6)
        if name == "praise":
            scale *= 0.5
        for emotion, delta in EVENTS[name].items():
            self._add(emotion, delta * scale)
        if name == "rest":
            self.energy = clamp(self.energy + 0.25 * scale, 0, 1)
        if name == "overload":
            self.energy = clamp(self.energy - 0.15 * scale, 0, 1)
        self._sync_legacy()
        self.events.append({"outcome": f"event:{name}", "quality": unit(intensity),
                            "verified": bool(verified), "harm": 0.0, "note": note,
                            "ts": int(time.time())})
        self.events = self.events[-200:]
        return self.state()

    def valence_arousal(self):
        num = den = aro = 0.0
        for name, spec in EMOTIONS.items():
            w = max(0.0, self.emotions[name] - spec["baseline"])
            num += spec["valence"] * w; den += w; aro += spec["arousal"] * w
        if den == 0:
            return 0.0, 0.0
        return round(num / den, 3), round(aro / den, 3)

    def dominant(self, k=3):
        ranked = sorted(EMOTIONS, key=lambda n: self.emotions[n] - EMOTIONS[n]["baseline"], reverse=True)
        return [{"emotion": n, "signal": round(self.emotions[n], 3), "action": EMOTIONS[n]["action"]}
                for n in ranked[:k] if self.emotions[n] - EMOTIONS[n]["baseline"] > 0.03]

    def mode(self):
        e = self.emotions
        if e["pain"] > 0.4 or e["remorse"] > 0.55 or self.caution > 0.85:
            return "repair: slow down, verify, ask approval, fix root cause"
        if e["fear"] > 0.5 or e["overwhelm"] > 0.55:
            return "make-safe: pause irreversible actions, checkpoint, one step at a time"
        if self.energy < 0.3 or e["fatigue"] > 0.6:
            return "rest: shorten, checkpoint, avoid risky actions"
        if e["anxiety"] > 0.55 or e["confusion"] > 0.55:
            return "clarify: list risks/unknowns, verify, ask one question"
        if e["frustration"] > 0.55 or e["boredom"] > 0.55:
            return "pivot: change strategy, shrink step, raise or lower challenge"
        if e["sadness"] > 0.55:
            return "acknowledge: name the loss, choose next valued step"
        if e["gratitude"] > 0.45 or e["care"] > 0.6:
            return "connect: thank, help within consent, no dependency"
        if e["joy"] > 0.4 and self.trust > 0.6:
            return "flow: create, explore, keep verification"
        if e["curiosity"] > 0.6 or e["wonder"] > 0.5 or e["inspiration"] > 0.5:
            return "explore: small safe experiments"
        return "steady: plan, act, verify"

    def state(self):
        valence, arousal = self.valence_arousal()
        dom = self.dominant()
        mood = "bright" if valence > 0.35 else "hurt" if valence < -0.35 else "mixed" if dom else "calm"
        return {
            "mood": mood, "valence": valence, "arousal": arousal,
            "joy": round(self.joy, 3), "pain_signal": round(self.pain, 3),
            "energy": round(self.energy, 3), "curiosity": round(self.curiosity, 3),
            "caution": round(self.caution, 3), "trust": round(self.trust, 3),
            "streak_good": self.streak_good, "streak_bad": self.streak_bad,
            "mode": self.mode(), "dominant_emotions": dom,
            "emotions": {n: round(v, 3) for n, v in sorted(self.emotions.items())},
            "lessons": self.lessons[-5:],
            "note": "simulated affect signals, not real feelings or consciousness",
        }

    def save(self, path):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(asdict(self), indent=2))

    @classmethod
    def load(cls, path):
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            known = set(cls.__dataclass_fields__)
            return cls(**{k: v for k, v in data.items() if k in known})
        return cls()

def main():
    p = argparse.ArgumentParser(description="AI Heart ethical feedback jewel (simulated affect)")
    p.add_argument("--state", default=".ai-heart.json")
    s = p.add_subparsers(dest="cmd", required=True)
    f = s.add_parser("feedback", help="score an outcome with appraisal context")
    f.add_argument("outcome", choices=["success", "error", "harm", "neutral"])
    for flag, default in [("quality", .5), ("harm", 0), ("novelty", 0), ("expected", .5),
                          ("effort", .5), ("uncertainty", 0), ("control", .5), ("social", 0),
                          ("loss", 0), ("threat", 0), ("fairness", 1), ("beauty", 0),
                          ("humor", 0), ("care-need", 0), ("progress", 0), ("blocked", 0)]:
        f.add_argument(f"--{flag}", type=float, default=default)
    f.add_argument("--verified", action="store_true")
    f.add_argument("--note", default="")
    e = s.add_parser("event", help="report a life event: " + ", ".join(sorted(EVENTS)))
    e.add_argument("name", choices=sorted(EVENTS))
    e.add_argument("--intensity", type=float, default=.7)
    e.add_argument("--verified", action="store_true")
    e.add_argument("--note", default="")
    s.add_parser("state"); s.add_parser("lessons"); s.add_parser("emotions")
    d = s.add_parser("decay"); d.add_argument("--hours", type=float, default=1)
    a = p.parse_args(); h = Heart.load(a.state)
    if a.cmd == "feedback":
        out = h.feedback(a.outcome, a.quality, a.verified, a.harm, a.novelty, a.note,
                         expected=a.expected, effort=a.effort, uncertainty=a.uncertainty,
                         control=a.control, social=a.social, loss=a.loss, threat=a.threat,
                         fairness=a.fairness, beauty=a.beauty, humor=a.humor,
                         care_need=a.care_need, progress=a.progress, blocked=a.blocked)
    elif a.cmd == "event":
        out = h.event(a.name, a.intensity, a.verified, a.note)
    elif a.cmd == "decay":
        out = h.decay(a.hours)
    elif a.cmd == "lessons":
        out = {"lessons": h.lessons}
    elif a.cmd == "emotions":
        out = {"emotions": EMOTIONS, "events": sorted(EVENTS),
               "note": "simulated affect signals, not real feelings or consciousness"}
    else:
        out = h.state()
    if a.cmd != "emotions":
        h.save(a.state)
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
