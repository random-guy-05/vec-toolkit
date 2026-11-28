import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

SPIKES = (4.0, 3.0, 2.0, 1.5, 1.2, 0.3)      # the last is below the sqrt(p/n) = 0.632 threshold


class TestDimension(unittest.TestCase):
    def test_noise_eigenvalues_stay_below_edge(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            ev = tool.covariance_eigenvalues(rng.standard_normal((600, 150)) * 3.0)
            edge = tool.mp_edge(600, 150, 9.0)
            self.assertLess(ev[0], 1.04 * edge)
            self.assertGreater(ev[0], 0.93 * edge)
            # mean eigenvalue equals the noise variance
            self.assertAlmostEqual(ev.mean() / 9.0, 1.0, delta=0.02)

    def test_sigma2_estimate_and_k(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X = tool.make_data(rng, 500, 200, tuple(6.25 * s for s in SPIKES), sigma=2.5)
            k, s2, ev = tool.n_components_mp(X)
            self.assertEqual(k, 5)
            self.assertAlmostEqual(s2, 6.25, delta=0.4)
            self.assertGreater(int(np.sum(ev > tool.mp_edge(500, 200, 1.0))), 100)   # wrong sigma2 over-counts badly

    def test_spike_threshold_behaviour(self):
        # a spike far below sqrt(p/n) is not separated from the bulk; one far above is
        rng = np.random.default_rng(1)
        n, p = 800, 200
        ev_weak = tool.covariance_eigenvalues(tool.make_data(rng, n, p, (0.15,)))
        ev_strong = tool.covariance_eigenvalues(tool.make_data(rng, n, p, (1.5,)))
        self.assertLess(ev_weak[0], 1.05 * tool.mp_edge(n, p))
        self.assertGreater(ev_strong[0], 1.2 * tool.mp_edge(n, p))
        # BBP: a strong spike l gives eigenvalue (1 + l)(1 + gamma / l)
        self.assertAlmostEqual(ev_strong[0], (1 + 1.5) * (1 + 0.25 / 1.5), delta=0.15)

    def test_parallel_analysis_pure_noise_and_planted(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            self.assertEqual(tool.parallel_analysis(rng.standard_normal((300, 100)), n_perm=20, seed=seed)[0], 0)
            X = tool.make_data(rng, 500, 200, SPIKES)
            k_pa = tool.parallel_analysis(X, n_perm=20, seed=seed)[0]
            self.assertIn(k_pa, (5, 6, 7))                 # slightly liberal, never misses a real one

    def test_permutation_keeps_marginals(self):
        rng = np.random.default_rng(0)
        X = rng.exponential(size=(200, 30))
        P = tool.permute_columns(X, rng)
        self.assertTrue(np.allclose(np.sort(P, 0), np.sort(X, 0)))
        self.assertFalse(np.allclose(P, X))

    def test_gene_specific_noise_needs_scaling(self):
        rng = np.random.default_rng(3)
        gene_sd = np.exp(rng.normal(0, 0.4, 200))
        X = tool.make_data(rng, 500, 200, tuple(2.0 * s for s in SPIKES), gene_sd=gene_sd)
        self.assertGreater(tool.n_components_mp(X)[0], 20)
        Xs = (X - X.mean(0)) / X.std(0)
        self.assertIn(tool.n_components_mp(Xs)[0], (5, 6, 7))

    def test_demo(self):
        out = tool.run_demo(3)
        self.assertEqual(out["pure_noise"]["k_parallel_analysis"], 0)


if __name__ == "__main__":
    unittest.main()
