import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("bd054_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestLadder(unittest.TestCase):
    def test_ladder_blunts_boosting(self):
        for s in range(3):
            r = tool.run_demo(s, reps=10)
            gain_naive = r["naive"]["attack_final_holdout_acc"] - 0.5
            gain_ladder = r["ladder"]["attack_final_holdout_acc"] - 0.5
            self.assertGreater(gain_naive, 0.04)
            self.assertLess(gain_ladder, 0.5 * gain_naive)

    def test_release_rule(self):
        b = tool.Ladder(0.01)
        self.assertAlmostEqual(b.release(0.553), 0.55)
        self.assertAlmostEqual(b.release(0.556), 0.55)     # not > best + eta
        self.assertAlmostEqual(b.release(0.571), 0.57)
        self.assertAlmostEqual(b.release(0.40), 0.57)      # never goes down

    def test_honest_tracked(self):
        for s in range(3):
            r = tool.run_demo(s, reps=2)["honest_team"]
            self.assertLess(abs(r["ladder_released"][-1] - 0.65), 0.03)
            self.assertEqual(sorted(r["ladder_released"]), r["ladder_released"])


if __name__ == "__main__":
    unittest.main()
