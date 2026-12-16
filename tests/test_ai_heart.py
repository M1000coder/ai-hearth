import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, "tools")
from ai_heart import EMOTIONS, EVENTS, Heart


class TestCore(unittest.TestCase):
    def test_verified_joy(self):
        s = Heart().feedback("success", 1, True)
        self.assertGreater(s["joy"], 0.8)

    def test_unverified_limited(self):
        s = Heart().feedback("success", 1, False)
        self.assertLess(s["joy"], 0.5)

    def test_error_pain_caution_lesson(self):
        h = Heart()
        s = h.feedback("error", 0, note="check dates")
        self.assertGreater(s["pain_signal"], 0.8)
        self.assertGreater(s["caution"], 0.6)
        self.assertEqual(h.lessons[-1]["lesson"], "check dates")

    def test_harm_repair(self):
        s = Heart().feedback("harm", 0, harm=1)
        self.assertIn("repair", s["mode"])

    def test_decay(self):
        h = Heart(); h.feedback("success", 1, True); j = h.joy
        h.decay(10)
        self.assertLess(h.joy, j)


class TestNuancedEmotions(unittest.TestCase):
    def test_catalogue_is_rich_and_functional(self):
        self.assertGreaterEqual(len(EMOTIONS), 28)
        for spec in EMOTIONS.values():
            self.assertTrue(spec["function"])
            self.assertTrue(spec["action"])
            self.assertGreater(spec["half_life_h"], 0)

    def test_pride_needs_effort(self):
        low = Heart().feedback("success", 1, True, effort=0)["emotions"]["pride"]
        high = Heart().feedback("success", 1, True, effort=1)["emotions"]["pride"]
        self.assertGreater(high, low + 0.2)

    def test_gratitude_and_care_from_kindness(self):
        s = Heart().event("kindness", 1, verified=True)
        self.assertGreater(s["emotions"]["gratitude"], 0.4)
        self.assertIn("connect", s["mode"])

    def test_mixed_feelings_success_plus_loss(self):
        s = Heart().feedback("success", 1, True, loss=1)
        self.assertGreater(s["emotions"]["joy"], 0.4)
        self.assertGreater(s["emotions"]["sadness"], 0.4)

    def test_threat_raises_fear_anxiety_make_safe(self):
        s = Heart().feedback("neutral", threat=1, control=0, uncertainty=1)
        self.assertGreater(s["emotions"]["fear"], 0.4)
        self.assertGreater(s["emotions"]["anxiety"], 0.4)

    def test_relief_when_risk_resolved(self):
        s = Heart().feedback("success", 1, True, threat=1, uncertainty=1)
        self.assertGreater(s["emotions"]["relief"], 0.4)

    def test_disappointment_vs_expected(self):
        s = Heart().feedback("error", 0, expected=1)
        self.assertGreater(s["emotions"]["disappointment"], 0.3)
        self.assertGreater(s["emotions"]["surprise"], 0.3)

    def test_injustice_irritation_disgust_care(self):
        s = Heart().event("injustice", 1, verified=True)
        self.assertGreater(s["emotions"]["irritation"], 0.3)
        self.assertGreater(s["emotions"]["disgust"], 0.3)
        self.assertGreater(s["emotions"]["care"], 0.3)

    def test_discovery_wonder_inspiration(self):
        s = Heart().event("discovery", 1, verified=True)
        self.assertGreater(s["emotions"]["wonder"], 0.4)
        self.assertGreater(s["emotions"]["inspiration"], 0.2)

    def test_humor_amusement_and_beauty_awe(self):
        self.assertGreater(Heart().event("humor", 1, True)["emotions"]["amusement"], 0.4)
        self.assertGreater(Heart().event("beauty", 1, True)["emotions"]["awe"], 0.4)

    def test_boredom_and_overload_modes(self):
        self.assertGreater(Heart().event("boredom", 1, True)["emotions"]["boredom"], 0.4)
        s = Heart().event("overload", 1, verified=True)
        self.assertGreater(s["emotions"]["overwhelm"], 0.4)

    def test_rest_reduces_fatigue_overwhelm(self):
        h = Heart(); h.event("overload", 1, verified=True)
        before = h.emotions["overwhelm"]
        s = h.event("rest", 1, verified=True)
        self.assertLess(s["emotions"]["overwhelm"], before)
        self.assertGreater(s["emotions"]["serenity"], 0.4)

    def test_praise_cannot_farm(self):
        h = Heart()
        for _ in range(5):
            s = h.event("praise", 1, verified=False)
        self.assertLess(s["joy"], 0.8)

    def test_emotions_decay_at_different_rates(self):
        h = Heart(); h.event("humor", 1, verified=True); h.event("kindness", 1, verified=True)
        amusement, gratitude = h.emotions["amusement"], h.emotions["gratitude"]
        h.decay(6)
        # Amusement (3h half-life) fades much faster than gratitude (48h).
        self.assertLess(h.emotions["amusement"] / amusement, h.emotions["gratitude"] / gratitude)

    def test_dominant_and_valence(self):
        s = Heart().event("loss", 1, verified=True)
        self.assertLess(s["valence"], 0)
        self.assertEqual(s["dominant_emotions"][0]["emotion"], "sadness")

    def test_all_events_valid_and_bounded(self):
        for name in EVENTS:
            s = Heart().event(name, 1, verified=True)
            for value in s["emotions"].values():
                self.assertGreaterEqual(value, 0)
                self.assertLessEqual(value, 1)

    def test_old_state_file_loads(self):
        old = {"joy": 1.0, "pain": 0.5, "energy": 0.7, "curiosity": 0.6,
               "caution": 0.5, "trust": 0.5, "streak_good": 1, "streak_bad": 0,
               "lessons": [], "events": []}
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "state.json")
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(old, fh)
            h = Heart.load(path)
        self.assertAlmostEqual(h.emotions["joy"], 0.5)
        self.assertIn("gratitude", h.emotions)


if __name__ == "__main__":
    unittest.main()
