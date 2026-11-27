import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestPortfolio(unittest.TestCase):
    def test_clark_vs_mc(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            mu = rng.uniform(70, 75, 2)
            s = rng.uniform(0.5, 3, 2)
            rho = rng.uniform(-0.9, 0.95)
            cov = np.array([[s[0] ** 2, rho * s[0] * s[1]], [rho * s[0] * s[1], s[1] ** 2]])
            Z = rng.standard_normal((300000, 2))
            self.assertAlmostEqual(tool.clark_emax2(mu[0], mu[1], s[0], s[1], rho),
                                   tool.emax_mc(mu, cov, (0, 1), Z), delta=0.02)

    def test_perfect_correlation_equal_sd(self):
        self.assertAlmostEqual(tool.clark_emax2(72, 71, 2, 2, 1.0), 72.0)

    def test_best_never_worse_than_topk(self):
        names, mu, cov = tool.build_candidates()
        for seed in range(3):
            Z = np.random.default_rng(seed).standard_normal((40000, len(mu)))
            topk = tuple(np.argsort(-mu)[:2])
            self.assertGreaterEqual(tool.best_subset(mu, cov, 2, Z)[1], tool.emax_mc(mu, cov, topk, Z) - 1e-12)

    def test_k1_is_argmax_mean(self):
        names, mu, cov = tool.build_candidates()
        Z = np.random.default_rng(0).standard_normal((40000, len(mu)))
        self.assertEqual(tool.best_subset(mu, cov, 1, Z)[0], (int(np.argmax(mu)),))

    def test_diverse_pair_chosen(self):
        names, mu, cov = tool.build_candidates()
        Z = np.random.default_rng(1).standard_normal((60000, len(mu)))
        idx, _ = tool.best_subset(mu, cov, 2, Z)
        self.assertNotEqual(set(idx), {0, 1})  # the near-duplicate top two are not the best pair


if __name__ == "__main__":
    unittest.main()
