import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestCovariation(unittest.TestCase):
    def test_column_shuffle_keeps_marginals_exactly(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            t = tool.modules(rng, n=200)
            self.assertEqual(tool.marginal_w1(tool.column_shuffle(t, rng), t), 0.0)

    def test_corr_distance_affine_invariance(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, y = tool.modules(rng, n=200), tool.modules(rng, n=200)
            a, b = rng.uniform(0.5, 3, x.shape[1]), rng.normal(size=x.shape[1])
            self.assertAlmostEqual(tool.corr_distance(x * a + b, y), tool.corr_distance(x, y), places=10)

    def test_detection(self):
        for seed in range(4):
            r = tool.run(seed)["results"]
            self.assertGreater(r["column_shuffled_truth"]["corr_distance"], 5 * r["replicate"]["corr_distance"])
            self.assertGreater(r["column_shuffled_truth"]["mmd2_median"], r["replicate"]["mmd2_median"])
            self.assertGreater(r["weaker_modules_noise_1.2"]["corr_distance"], 2 * r["replicate"]["corr_distance"])


if __name__ == "__main__":
    unittest.main()
