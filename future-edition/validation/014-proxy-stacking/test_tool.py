import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestStacking(unittest.TestCase):
    def test_projection(self):
        np.testing.assert_allclose(tool.project_simplex(np.array([0.5, 0.5])), [0.5, 0.5])
        np.testing.assert_allclose(tool.project_simplex(np.array([2.0, 0.0])), [1.0, 0.0])
        for seed in range(5):
            w = tool.project_simplex(np.random.default_rng(seed).normal(size=6))
            self.assertAlmostEqual(w.sum(), 1.0)
            self.assertTrue(np.all(w >= 0))

    def test_exact_proxy_dominates(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            y = rng.uniform(50, 90, 12)
            Xp = np.column_stack([2 + 0.5 * y, rng.normal(size=12), y + rng.normal(0, 3, 12)])
            P = tool.loo_matrix(Xp, y)
            self.assertGreater(tool.pseudo_bma_weights(P, y)[0], 0.99)
            self.assertGreater(tool.stacking_weights(P, y)[0], 0.95)

    def test_stacking_objective_beats_vertices(self):
        for seed in range(4):
            Xp, y = tool.make_anchors(np.random.default_rng(seed))
            P = tool.loo_matrix(Xp, y)
            w = tool.stacking_weights(P, y)
            obj = np.sum((y - P @ w) ** 2)
            self.assertLessEqual(obj, np.min(np.sum((y[:, None] - P) ** 2, 0)) + 1e-6)

    def test_noise_proxy_gets_little_weight(self):
        Xp, y = tool.make_anchors(np.random.default_rng(3), n=40)
        P = tool.loo_matrix(Xp, y)
        self.assertLess(tool.stacking_weights(P, y)[2], 0.1)


if __name__ == "__main__":
    unittest.main()
