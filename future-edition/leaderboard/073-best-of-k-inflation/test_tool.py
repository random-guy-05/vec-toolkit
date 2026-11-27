import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestBestOfK(unittest.TestCase):
    def test_closed_forms(self):
        self.assertAlmostEqual(tool.expected_max_normal(1), 0.0, places=6)
        self.assertAlmostEqual(tool.expected_max_normal(2), 1 / math.sqrt(math.pi), places=6)
        self.assertAlmostEqual(tool.expected_max_normal(3), 3 / (2 * math.sqrt(math.pi)), places=6)

    def test_monte_carlo(self):
        rng = np.random.default_rng(0)
        for k in (5, 20):
            mc = rng.normal(size=(40000, k)).max(1).mean()
            self.assertAlmostEqual(tool.expected_max_normal(k), mc, delta=0.02)

    def test_monotone_in_k(self):
        e = [tool.expected_max_normal(k) for k in (1, 2, 4, 8, 16, 32)]
        self.assertTrue(all(b > a for a, b in zip(e, e[1:])))

    def test_pooled_sd(self):
        rng = np.random.default_rng(1)
        subs = [rng.normal(m, 2.0, 50) for m in rng.normal(0, 10, 30)]
        self.assertAlmostEqual(tool.pooled_sd(subs), 2.0, delta=0.1)

    def test_adjustment_helps_on_average(self):
        raw, adj, err_raw, err_adj = [], [], [], []
        for seed in range(1, 13):
            out = tool.run(seed)
            raw.append(out["kendall_tau_vs_truth"]["raw_best"])
            adj.append(out["kendall_tau_vs_truth"]["adjusted"])
            err_raw.append(out["mean_abs_error_vs_truth"]["raw_best"])
            err_adj.append(out["mean_abs_error_vs_truth"]["adjusted"])
        self.assertGreater(np.mean(adj), np.mean(raw))
        self.assertLess(np.mean(err_adj), np.mean(err_raw))


if __name__ == "__main__":
    unittest.main()
