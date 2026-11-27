import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestLevers(unittest.TestCase):
    def test_additive_function_adds_up(self):
        for seed in range(4):
            g = np.random.default_rng(seed).normal(size=5)
            rep = tool.additivity_report(lambda z: 60 + z @ g, 5)
            self.assertAlmostEqual(rep["overestimate_if_summed"], 0.0, places=9)
            self.assertLess(np.abs(rep["pairwise_interactions"]).max(), 1e-9)

    def test_quadratic_coefficients_exact(self):
        for seed in range(4):
            w = tool.QuadraticWorld(np.random.default_rng(seed))
            D = tool.factorial_design(4)
            _, main, inter = tool.fit_effects(D, np.array([w.score(z) for z in D]))
            m_ex, i_ex = w.exact_effects()
            np.testing.assert_allclose(main, m_ex, atol=1e-8)
            np.testing.assert_allclose(inter, i_ex, atol=1e-8)

    def test_overlapping_levers_subadditive(self):
        for seed in range(5):
            w = tool.QuadraticWorld(np.random.default_rng(seed), overlap=0.7)
            rep = tool.additivity_report(w.score, 4)
            self.assertGreater(rep["overestimate_if_summed"], 0.0)
            self.assertGreaterEqual(rep["best_subset_gain"], rep["measured_all_on_gain"])

    def test_orthogonal_levers_additive(self):
        e = np.zeros(4); e[:2] = 1.0
        d = np.eye(4)[:2] * 0.5
        f = lambda z: 100 - np.sum((e - z @ d) ** 2)
        rep = tool.additivity_report(f, 2)
        self.assertAlmostEqual(rep["overestimate_if_summed"], 0.0, places=12)

    def test_design_size(self):
        self.assertEqual(tool.factorial_design(3).shape, (8, 3))


if __name__ == "__main__":
    unittest.main()
