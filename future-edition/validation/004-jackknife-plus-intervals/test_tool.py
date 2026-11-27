import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestJackknifePlus(unittest.TestCase):
    def test_coverage_beats_naive_and_meets_theory(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            s = tool.coverage_simulation(rng, n=6, alpha=0.2, reps=300)
            self.assertGreaterEqual(s["coverage_jackknife_plus"], 0.6 - 0.04)   # >= 1 - 2 alpha
            self.assertGreater(s["coverage_jackknife_plus"], s["coverage_naive"])

    def test_interval_ordered_and_contains_point_noise_free_limit(self):
        x = np.linspace(0, 10, 8)
        y = 2 + 3 * x
        iv = tool.jackknife_plus(x, y, 5.0)
        self.assertAlmostEqual(iv["lo"], iv["hi"], places=8)
        self.assertAlmostEqual(iv["point"], 17.0, places=8)

    def test_width_grows_with_noise(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = rng.uniform(0, 10, 10)
            e = rng.normal(0, 1, 10)
            w1 = tool.jackknife_plus(x, x + e, 5.0)
            w3 = tool.jackknife_plus(x, x + 3 * e, 5.0)
            self.assertGreater(w3["hi"] - w3["lo"], w1["hi"] - w1["lo"])

    def test_guarantee_flag(self):
        x = np.arange(4.0)
        self.assertFalse(tool.jackknife_plus(x, x, 1.0, alpha=0.05)["guarantee_valid"])
        x = np.arange(9.0)
        self.assertTrue(tool.jackknife_plus(x, x, 1.0, alpha=0.2)["guarantee_valid"])

    def test_claim_mentions_anchor_count(self):
        x = np.arange(7.0)
        r = tool.claim_report(x, 2 * x + np.sin(x), 3.0)
        self.assertIn("7 exactly known anchors", r["claim"])


if __name__ == "__main__":
    unittest.main()
