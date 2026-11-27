import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("bd043_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestCap(unittest.TestCase):
    def test_split_half_is_four_times_oracle(self):
        for s in range(3):
            r = tool.run_demo(s)
            self.assertLess(abs(r["mean_splithalf_over_oracle_ratio_200_reps"] - 4.0), 0.6)

    def test_cap_creates_ties_and_loses_order(self):
        for s in range(4):
            r = tool.run_demo(s)
            self.assertGreaterEqual(r["teams_at_cap_100"], 2)
            k = r["kendall_tau_vs_true_quality"]
            self.assertGreaterEqual(k["uncapped"], k["capped"])

    def test_noise_matched_ceiling_puts_perfect_near_100(self):
        for s in range(4):
            r = tool.run_demo(s)["perfect_prediction_skill"]
            self.assertLess(abs(r["noise_matched_ceiling"] - 100), 8)
            self.assertGreater(r["split_half_ceiling"], 103)

    def test_skill_anchors(self):
        self.assertEqual(tool.skill(3.0, 3.0, 1.0), 50.0)
        self.assertEqual(tool.skill(1.0, 3.0, 1.0), 100.0)
        self.assertEqual(tool.skill(0.0, 3.0, 1.0, cap=100.0), 100.0)

    def test_oracle_estimate_unbiased(self):
        rng = np.random.default_rng(3)
        est = [tool.oracle_error_estimate(rng.normal(size=(100, 10)) * 2) for _ in range(300)]
        self.assertLess(abs(np.mean(est) - 40 / 100), 0.02)


if __name__ == "__main__":
    unittest.main()
