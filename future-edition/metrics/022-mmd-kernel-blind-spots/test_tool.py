import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestKernels(unittest.TestCase):
    def test_linear_is_squared_mean_difference(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            x, y = rng.normal(size=(70, 6)), rng.normal(size=(50, 6)) * 2 + 0.3
            dm = x.mean(0) - y.mean(0)
            self.assertAlmostEqual(tool.mmd2_v(x, y, tool.k_linear), float(dm @ dm), places=9)

    def test_poly2_blind_to_matched_moments_gaussian_is_not(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            x = rng.normal(size=(200, 4))
            y = tool.match_moments(rng.exponential(size=(200, 4)), x)
            self.assertLess(abs(tool.mmd2_v(x, y, tool.k_poly2)), 1e-8)
            self.assertLess(abs(tool.mmd2_v(x, y, tool.k_linear)), 1e-9)
            self.assertGreater(tool.mmd2_v(x, y, lambda a, b: tool.k_gauss(a, b, 1.0)), 1e-3)

    def test_detection_pattern(self):
        for seed in range(3):
            r = tool.run(seed)["results"]
            self.assertTrue(r["mean_shift"]["linear"]["detected"])
            self.assertFalse(r["variance_change"]["linear"]["detected"])
            self.assertTrue(r["variance_change"]["poly2"]["detected"])
            self.assertFalse(r["shape_only_bimodal"]["linear"]["detected"])
            self.assertFalse(r["shape_only_bimodal"]["poly2"]["detected"])
            self.assertTrue(r["shape_only_bimodal"]["gaussian_quarter_median"]["detected"])
            self.assertTrue(r["variance_change"]["gaussian_median"]["detected"])


if __name__ == "__main__":
    unittest.main()
