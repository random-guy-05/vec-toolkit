import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestVariogram(unittest.TestCase):
    def test_pair_weighted_gamma_equals_unbiased_variance(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            xyz, z = rng.random((120, 3)), rng.normal(size=120)
            g, c = tool.semivariogram(xyz, z, np.linspace(0, 2.0, 9))  # covers all pairs
            self.assertEqual(c.sum(), 120 * 119 / 2)
            ok = c > 0
            self.assertAlmostEqual(np.sum(c[ok] * g[ok]) / c.sum(), z.var(ddof=1), places=10)

    def test_scaling_and_shift(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            xyz, z = tool.sample(rng, 150, 0.2)
            e = np.linspace(0, 1.2, 7)
            g1, _ = tool.semivariogram(xyz, z, e)
            g2, _ = tool.semivariogram(xyz, 3 * z + 5, e)
            np.testing.assert_allclose(g2, 9 * g1, rtol=1e-10)

    def test_behaviour(self):
        for seed in range(3):
            out = tool.run(seed)
            p = out["predictions"]
            self.assertLess(p["amplitude_x1.5"]["normalised_distance"], 1e-9)
            self.assertGreater(p["amplitude_x1.5"]["raw_distance"], p["replicate_same_process"]["raw_distance"])
            self.assertGreater(p["shuffled_across_cells"]["normalised_distance"], 2 * p["replicate_same_process"]["normalised_distance"])
            lr = p["longer_range_0.4"]["practical_range"]
            self.assertTrue(lr is None or lr > out["truth"]["practical_range"])
            self.assertAlmostEqual(out["truth"]["gamma_over_all_pairs"], out["truth"]["variance"], places=3)


if __name__ == "__main__":
    unittest.main()
