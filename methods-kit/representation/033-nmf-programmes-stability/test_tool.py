import importlib.util
import itertools
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestNMF(unittest.TestCase):
    def test_kl_objective_never_increases(self):
        for seed in range(3):
            X, _, _, _ = tool.make_programme_counts(np.random.default_rng(seed), n_cells=80, n_genes=40)
            for k in (2, 4, 6):
                W, H, hist = tool.nmf_kl(X, k, n_iter=150, seed=seed, return_history=True)
                self.assertLessEqual(np.max(np.diff(hist)), 1e-6 * hist[0])
                self.assertTrue(np.all(W >= 0) and np.all(H >= 0))
                self.assertTrue(np.allclose(H.sum(1), 1.0))

    def test_kl_divergence_zero_only_at_equality(self):
        rng = np.random.default_rng(0)
        X = rng.poisson(3.0, (20, 10)).astype(float)
        self.assertAlmostEqual(tool.kl_divergence(X, X + 1e-12 * (X == 0)), 0.0, delta=1e-6)
        self.assertGreater(tool.kl_divergence(X, X + 0.5), 0.0)

    def test_exact_low_rank_matrix_is_reproduced(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            W0 = rng.gamma(1.0, 1.0, (50, 3))
            H0 = rng.gamma(1.0, 1.0, (3, 30))
            X = W0 @ H0
            W, H = tool.nmf_kl(X, 3, n_iter=1500, seed=seed)
            self.assertLess(np.abs(W @ H - X).max() / X.max(), 0.02)

    def test_planted_programmes_recovered(self):
        for seed in range(3):
            X, U, H_true, _ = tool.make_programme_counts(np.random.default_rng(seed))
            W, H = tool.nmf_kl(X, 4, n_iter=300, seed=seed)
            _, sims = tool.best_match(tool.cosine_matrix(H, H_true))
            self.assertGreater(sims.min(), 0.98)

    def test_best_match_agrees_with_brute_force_and_is_permutation_invariant(self):
        rng = np.random.default_rng(3)
        for _ in range(5):
            C = rng.uniform(size=(5, 5))
            p, sims = tool.best_match(C)
            brute = max(C[np.arange(5), list(q)].sum() for q in itertools.permutations(range(5)))
            self.assertAlmostEqual(sims.sum(), brute)
        H = rng.uniform(size=(4, 12))
        perm = np.array([2, 0, 3, 1])
        p, sims = tool.best_match(tool.cosine_matrix(H, H[perm] * 7.0))   # rescaling and reordering do not matter
        self.assertTrue(np.allclose(sims, 1.0))
        self.assertTrue(np.array_equal(perm[p], np.arange(4)))

    def test_stability_peaks_at_planted_k(self):
        for seed in range(3):
            X, _, _, _ = tool.make_programme_counts(np.random.default_rng(seed + 10), n_cells=150)
            stab = {k: tool.programme_stability(X, k, n_restarts=5, n_iter=200, seed=seed)[0] for k in (3, 4, 5)}
            self.assertGreater(stab[4], 0.98)
            self.assertGreater(stab[4], stab[3] + 0.1)
            self.assertGreater(stab[4], stab[5] + 0.1)

    def test_objective_keeps_falling_past_planted_k(self):
        # the fit always improves with k, so the objective alone cannot choose k
        X, _, _, _ = tool.make_programme_counts(np.random.default_rng(4), n_cells=120)
        kl = [tool.kl_divergence(X, np.dot(*tool.nmf_kl(X, k, 200, seed=0))) for k in (3, 4, 5, 6)]
        self.assertTrue(all(a > b for a, b in zip(kl, kl[1:])))

    def test_consensus_dispersion_range(self):
        W = np.eye(3)[np.repeat(np.arange(3), 5)]
        self.assertAlmostEqual(tool.consensus_dispersion([(W, None)] * 4), 1.0)
        rng = np.random.default_rng(0)
        fits = [(rng.uniform(size=(200, 2)), None) for _ in range(40)]
        self.assertLess(tool.consensus_dispersion(fits), 0.1)


if __name__ == "__main__":
    unittest.main()
