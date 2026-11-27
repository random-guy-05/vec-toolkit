import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestBandwidth(unittest.TestCase):
    def test_ranking_flips_between_small_and_large_bandwidth(self):
        for seed in range(4):
            out = tool.run(seed)
            self.assertEqual(out["sweep"][0]["worse"], "A", seed)
            self.assertEqual(out["sweep"][-1]["worse"], "B", seed)
            self.assertGreaterEqual(len(out["ranking_flips_at_sigma_over_median"]), 1)

    def test_large_sigma_closed_form(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = rng.normal(size=(150, 5))
            y = rng.normal(size=(120, 5)) + 0.4
            s = 1e3
            got = s * s * tool.mmd2_unbiased(x, y, s)
            self.assertAlmostEqual(got, tool.large_sigma_limit(x, y), delta=1e-3 * (1 + abs(got)))

    def test_joint_rescaling_invariance(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, y = rng.normal(size=(80, 4)), rng.normal(size=(90, 4)) * 1.3
            a = tool.mmd2_unbiased(x, y, 1.7)
            b = tool.mmd2_unbiased(3 * x, 3 * y, 3 * 1.7)
            self.assertAlmostEqual(a, b, places=10)

    def test_replicate_near_zero_and_pooled_bandwidth_differs(self):
        for seed in range(3):
            out = tool.run(seed)
            for r in out["sweep"]:
                self.assertLess(abs(r["mmd2_replicate"]), max(r["mmd2_A"], r["mmd2_B"]))
            p = out["pooled_median_bandwidth_per_submission"]
            self.assertGreater(p["A_fine_error"], p["replicate"])


if __name__ == "__main__":
    unittest.main()
