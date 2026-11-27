import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestIsotonic(unittest.TestCase):
    def test_known_pava(self):
        np.testing.assert_allclose(tool.pava([1, 3, 2]), [1, 2.5, 2.5])
        np.testing.assert_allclose(tool.pava([3, 2, 1]), [2, 2, 2])

    def test_monotone_and_mean_preserving(self):
        for seed in range(6):
            rng = np.random.default_rng(seed)
            y = rng.normal(0, 1, 30)
            f = tool.pava(y)
            self.assertTrue(np.all(np.diff(f) >= -1e-12))
            self.assertAlmostEqual(f.mean(), y.mean(), places=10)

    def test_idempotent_on_monotone(self):
        for seed in range(4):
            y = np.sort(np.random.default_rng(seed).normal(size=15))
            np.testing.assert_allclose(tool.pava(y), y)

    def test_ties_pooled(self):
        kx, ky = tool.fit_isotonic([1, 1, 2], [0, 2, 5])
        np.testing.assert_allclose(kx, [1, 2])
        np.testing.assert_allclose(ky, [1, 5])

    def test_isotonic_wins_with_many_anchors_on_curved_truth(self):
        for seed in range(3):
            row = tool.simulate(seed, sizes=(48,), reps=15)[0]
            self.assertLess(row["loo_mae_isotonic"], row["loo_mae_linear"])

    def test_linear_wins_with_few_anchors_on_mild_curvature(self):
        for seed in range(3):
            row = tool.simulate(seed, sizes=(6,), reps=40, scale=40.0)[0]
            self.assertLess(row["loo_mae_linear"], row["loo_mae_isotonic"])

    def test_no_extrapolation(self):
        m = tool.fit_isotonic([0, 1, 2], [0, 1, 2])
        self.assertEqual(float(tool.predict_isotonic(m, 10)), 2.0)


if __name__ == "__main__":
    unittest.main()
