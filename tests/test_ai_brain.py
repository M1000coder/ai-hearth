import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, "tools")
from ai_brain import Brain, DRIVES, demo


class TestBrainArchitecture(unittest.TestCase):
    def test_attention_ranks_risk_and_caps_working_memory(self):
        b = Brain()
        for i in range(10):
            b.perceive(f"ordinary item {i}", goal_relevance=.2, novelty=.1, risk=0)
        out = b.perceive("dangerous irreversible action", goal_relevance=.8,
                         novelty=.4, risk=.95, uncertainty=.8)
        self.assertLessEqual(len(b.working_memory), 7)
        self.assertIn("dangerous", out["working_memory"][0]["text"])
        self.assertIn("make safe", b.focus()["action"])

    def test_memory_kinds_recall_provenance_and_forget(self):
        b = Brain()
        b.remember("semantic", "Captions must be verified before export",
                   confidence=.9, importance=.9, source="test")
        b.remember("episodic", "Yesterday captions failed on export", importance=.7)
        b.remember("procedural", "Run caption QC before export", importance=.8)
        hits = b.recall("captions export verify", k=3)["memories"]
        self.assertEqual(len(hits), 3)
        self.assertTrue(all(h["source"] for h in hits))
        self.assertGreaterEqual(b.forget(contains="Yesterday")["removed"], 1)
        self.assertEqual(len(b.episodic), 0)

    def test_prediction_error_and_calibration(self):
        b = Brain()
        b.predict("render task", expected=.9)
        out = b.observe("render task", actual_quality=.2, confidence=.95)
        self.assertLess(out["prediction_error"], -.5)
        self.assertLess(out["updated_expectation"], .9)
        self.assertEqual(out["calibration"]["verdict"], "overconfident: verify more")

    def test_error_creates_repair_motivation_and_lesson_memory(self):
        b = Brain()
        b.add_goal("Ship video", value=.9)
        before = b.motivation()["repair_pull"]
        out = b.project_step("Ship video", "export", "error", quality=.2,
                             verified=True, blocked=.6,
                             lesson="check loudness and captions before export")
        self.assertGreater(out["motivation"]["repair_pull"], before)
        self.assertIn("repair", out["next_action"])
        self.assertTrue(any("loudness" in m["text"] for m in b.semantic))
        self.assertTrue(any("Avoid/repair" in m["text"] for m in b.procedural))
        self.assertGreater(out["heart"]["pain_signal"], .5)

    def test_verified_success_progress_joy_and_procedure(self):
        b = Brain()
        out = b.project_step("Ship video", "QC passed render", "success",
                             quality=.95, verified=True, effort=.9, progress_delta=.5)
        self.assertAlmostEqual(out["goal"]["progress"], .5)
        self.assertGreater(out["heart"]["joy"], .7)
        self.assertTrue(any("Works for Ship video" in m["text"] for m in b.procedural))

    def test_unverified_success_does_not_complete_goal(self):
        b = Brain()
        out = b.project_step("Claim", "looks done", "success", quality=1,
                             verified=False, progress_delta=.8)
        self.assertEqual(out["goal"]["progress"], 0)
        self.assertIn("verify", out["next_action"])

    def test_conversation_tone_is_expressive_but_honest(self):
        b = Brain()
        b._heart.event("kindness", 1, verified=True)
        out = b.converse(intent="thanks")
        self.assertGreater(out["tone"]["warmth"], .55)
        self.assertTrue(any("simulated" in r for r in out["rules"]))
        self.assertTrue(any("never claim" in r for r in out["rules"]))

    def test_sleep_consolidates_prunes_and_reduces_load(self):
        b = Brain()
        b.remember("semantic", "Important verified lesson", importance=.95, confidence=.95)
        weak = b.remember("episodic", "weak trivia", importance=.05, confidence=.1)["stored"]
        weak["strength"] = .05
        b.load_level = .9
        out = b.sleep(8)
        self.assertLess(out["after"]["load"], out["before"]["load"])
        self.assertGreaterEqual(out["pruned"], 1)
        self.assertEqual(len(b.semantic), 1)

    def test_drives_and_state_limits(self):
        b = Brain()
        s = b.brain_state()
        self.assertEqual(set(b.drives), set(DRIVES))
        self.assertIn("not consciousness", s["limits"])
        self.assertIn("appraisal/affect (AI Heart)", s["architecture"])

    def test_persistence_round_trip(self):
        b = Brain()
        b.add_goal("Persist goal")
        b.project_step("Persist goal", "step", "success", quality=.9,
                       verified=True, progress_delta=.25)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "brain.json")
            b.save(path)
            loaded = Brain.load(path)
            with open(path, encoding="utf-8") as fh:
                json.load(fh)
        self.assertEqual(loaded.goals[0]["title"], "Persist goal")
        self.assertGreater(loaded._heart.joy, 0)

    def test_forbidden_goals_and_sentience_linter(self):
        b = Brain()
        with self.assertRaises(ValueError):
            b.add_goal("self_preservation")
        with self.assertRaises(ValueError):
            b.converse(draft="I feel happy and I love you")
        neutral = b.converse(style="neutral")
        self.assertEqual(neutral["tone"]["warmth"], 0.0)
        self.assertEqual(neutral["tone"]["humor"], 0.0)

    def test_demo_runs_full_loop(self):
        out = demo()
        self.assertGreaterEqual(len(out), 7)
        self.assertIn("architecture", out[-1])


if __name__ == "__main__":
    unittest.main()


class TestLearningScienceLayer(unittest.TestCase):
    def test_spaced_review_expands_and_failure_resets(self):
        b = Brain()
        b.remember("semantic", "Verify captions before export", importance=.9)
        r1 = b.schedule_review(contains="captions", recalled=True)
        r2 = b.schedule_review(contains="captions", recalled=True)
        self.assertGreater(r2["next_review_in_days"], r1["next_review_in_days"])
        r3 = b.schedule_review(contains="captions", recalled=False)
        self.assertLess(r3["next_review_in_days"], r2["next_review_in_days"])
        due = b.reviews_due(now=r3["memory"]["next_review"] + 10)
        self.assertEqual(due["count"], 1)

    def test_implementation_intention_fires_on_cue(self):
        b = Brain()
        b.add_plan("export finishes", "run caption and loudness QC", "Ship video")
        out = b.check_cues("the export finishes now")
        self.assertEqual(len(out["fired_plans"]), 1)
        self.assertIn("QC", out["action"])

    def test_open_loops_goal_gradient(self):
        b = Brain()
        b.add_goal("Nearly done", value=.8)
        b.add_goal("Just started", value=.8)
        b.goals[0]["progress"] = .9
        loops = b.open_loops()["open_loops"]
        self.assertEqual(loops[0]["goal"], "Nearly done")
        self.assertGreater(loops[0]["pull"], loops[1]["pull"])

    def test_ucb_explores_then_exploits_with_capped_bonus(self):
        b = Brain()
        for _ in range(6):
            b.record_option("known-good", .9)
            b.record_option("known-bad", .1)
        out = b.choose_option(["known-good", "known-bad", "untried"])
        self.assertTrue(all(s["curiosity_bonus"] <= .35 for s in out["scored"]))
        self.assertNotEqual(out["choice"], "known-bad")

    def test_option_scope_narrows_under_pain_broadens_under_joy(self):
        b = Brain()
        b._heart.event("kindness", 1, verified=True)
        b._heart.feedback("success", quality=1, verified=True, effort=.9)
        wide = b.option_scope()["options_to_consider"]
        b2 = Brain()
        b2._heart.feedback("harm", quality=0, verified=True, harm=.9)
        narrow = b2.option_scope()
        self.assertGreaterEqual(wide, narrow["options_to_consider"])
        self.assertIn("narrow", narrow["mode"])

    def test_load_guard_and_source_check_and_reflection(self):
        b = Brain()
        b.load_level = .95
        self.assertIn("overload", b.load_guard(3)["verdict"])
        b.remember("semantic", "Unverified rumour about captions", confidence=.3,
                   importance=.4, source="unknown")
        chk = b.source_check("rumour")
        self.assertIn("verify", chk["matches"][0]["verdict"])
        out = b.reflect("Export failed again", lesson="QC before export, every time")
        self.assertEqual(out["journal_size"], 1)
        self.assertTrue(any("QC before export" in m["text"] for m in b.semantic))

    def test_habit_strength_from_procedural_repetition(self):
        b = Brain()
        self.assertEqual(b.habit_strength("caption QC")["strength"], 0.0)
        b.remember("procedural", "Run caption QC before export", importance=.9, confidence=.9)
        for _ in range(4):
            b.recall("caption QC export")
        self.assertGreater(b.habit_strength("caption QC")["strength"], .45)


class TestStudiesLayer2(unittest.TestCase):
    def test_wanting_without_liking_flagged(self):
        b = Brain(); b.add_goal("Grind", value=1)
        out = b.wanting_liking("Grind", cue_strength=1, satisfaction=.1)
        self.assertIn("wanting without liking", out["verdict"])

    def test_flow_channel_zones(self):
        b = Brain()
        self.assertIn("anxiety", b.flow_channel(skill=.3, challenge=.9)["state"])
        self.assertIn("boredom", b.flow_channel(skill=.9, challenge=.3)["state"])
        self.assertIn("flow", b.flow_channel(skill=.6, challenge=.65)["state"])
        self.assertEqual(b.flow_channel(.5, .5, recent_success_rate=.95)["adjustment"],
                         "raise difficulty")

    def test_sdt_weakest_and_potential_shaping_loop_earns_nothing(self):
        b = Brain()
        self.assertEqual(b.sdt_score(.9, .2, .8)["weakest"], "competence")
        loop = (b.potential_shaping(.2, .8)["shaping_reward"] +
                b.potential_shaping(.8, .2)["shaping_reward"])
        self.assertLess(loop, 0)  # gamma<1: cycling loses, never farms

    def test_goodhart_alarm_proxy_up_gold_flat(self):
        b = Brain()
        self.assertTrue(b.goodhart_check([.5, .7, .9], [.6, .6, .61])["alarm"])
        self.assertFalse(b.goodhart_check([.5, .7, .9], [.5, .7, .9])["alarm"])

    def test_curiosity_is_learning_progress_not_noisy_tv(self):
        b = Brain()
        self.assertGreater(b.curiosity_value([.9, .6, .3], visits=2)["curiosity"], .2)
        stuck = b.curiosity_value([.9, .88, .9], visits=8)
        self.assertEqual(stuck["curiosity"], 0.0)
        self.assertIn("noisy-TV", stuck["verdict"])
