import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestDelta(unittest.TestCase):
    def test_pearson_affine_invariance_and_ranks(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            a, b = rng.normal(size=50), rng.normal(size=50)
            self.assertAlmostEqual(tool.pearson(a, b), tool.pearson(3 * a + 7, b - 2), places=12)
        np.testing.assert_array_equal(tool.rankdata(np.array([3.0, 1.0, 3.0, 2.0])), [3.5, 1, 3.5, 2])
        self.assertIsNone(tool.pearson(np.zeros(5), np.arange(5.0)))

    def test_raw_correlation_saturates_delta_does_not(self):
        for seed in range(4):
            r = tool.run(seed)["results"]
            for k in ("copy_control_plus_noise", "wrong_sign_delta", "delta_on_wrong_genes"):
                self.assertGreater(r[k]["pearson_raw"], 0.8, k)
            self.assertIsNone(r["exact_copy_of_control"]["pearson_delta"])
            self.assertGreater(r["good_0.8x_delta_plus_noise"]["pearson_delta"], 0.6)
            self.assertLess(r["wrong_sign_delta"]["pearson_delta"], -0.9)
            self.assertLess(abs(r["delta_on_wrong_genes"]["pearson_delta"]), 0.3)

    def test_raw_corr_approximation(self):
        for seed in range(3):
            out = tool.run(seed)
            self.assertAlmostEqual(out["raw_corr_approx_for_wrong_sign"],
                                   out["results"]["wrong_sign_delta"]["pearson_raw"], delta=0.03)


if __name__ == "__main__":
    unittest.main()
