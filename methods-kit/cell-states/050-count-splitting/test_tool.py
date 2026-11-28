import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestCountSplitting(unittest.TestCase):
    def test_split_adds_up_and_has_expected_means(self):
        rng = np.random.default_rng(0)
        C = rng.poisson(5.0, (4000, 20))
        for size in (None, 2.0):
            tr, te = tool.split_counts(C, 0.3, rng, size)
            self.assertTrue(np.array_equal(tr + te, C))
            self.assertTrue(np.all(tr >= 0) and np.all(te >= 0))
            self.assertAlmostEqual(tr.mean() / C.mean(), 0.3, delta=0.01)

    def test_poisson_split_is_independent_for_poisson_data(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            C = rng.poisson(rng.lognormal(0.5, 0.6, 50), (3000, 50))
            self.assertLess(abs(tool.train_test_correlation(C, 0.5, rng)), 0.01)

    def test_poisson_split_fails_for_overdispersed_data_nb_split_works(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            mu = rng.lognormal(0.5, 0.6, 50)
            C = tool.simulate_nb(rng, 3000, mu, 3.0)
            self.assertGreater(tool.train_test_correlation(C, 0.5, rng), 0.1)
            self.assertLess(abs(tool.train_test_correlation(C, 0.5, rng, 3.0)), 0.015)

    def test_nb_split_moments(self):
        rng = np.random.default_rng(5)
        mu, b, eps = 6.0, 2.0, 0.4
        C = rng.poisson(rng.gamma(b, mu / b, 200000))
        tr, te = tool.split_counts(C, eps, rng, b)
        # train ~ NB(eps mu, eps b): var = m + m^2 / (eps b)
        m = eps * mu
        self.assertAlmostEqual(tr.var(), m + m * m / (eps * b), delta=0.4)
        self.assertAlmostEqual(np.corrcoef(tr, te)[0, 1], 0.0, delta=0.01)

    def test_naive_cluster_then_test_is_invalid_split_is_valid(self):
        for seed in range(3):
            self.assertGreater(tool.null_rate("naive", reps=6, seed=seed), 0.15)
            self.assertAlmostEqual(tool.null_rate("poisson_split", reps=8, seed=seed), 0.05, delta=0.02)
            self.assertAlmostEqual(tool.null_rate("nb_split", reps=8, seed=seed, size=3.0), 0.05, delta=0.02)

    def test_power_remains_for_real_structure(self):
        for seed in range(3):
            hit, fa = tool.power_demo(0.5, seed=seed)
            self.assertGreater(hit, 0.8)
            self.assertAlmostEqual(fa, 0.05, delta=0.03)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertIn("eps_0.5", out["two_real_groups_split_power"])


if __name__ == "__main__":
    unittest.main()
