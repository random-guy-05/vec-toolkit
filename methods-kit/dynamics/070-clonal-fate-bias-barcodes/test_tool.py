import importlib.util
import math
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestClonalFateBias(unittest.TestCase):
    def test_loglik_matches_gamma_formula(self):
        rng = np.random.default_rng(0)
        n = rng.integers(1, 15, 30)
        k = rng.binomial(n, 0.4)
        for a, b in ((0.7, 2.0), (3.0, 3.0), (10.0, 1.5)):
            lb = lambda x, y: math.lgamma(x) + math.lgamma(y) - math.lgamma(x + y)
            ref = sum(lb(kk + a, nn - kk + b) - lb(a, b) for kk, nn in zip(k, n))
            self.assertAlmostEqual(float(tool.betabinom_loglik(k, n, a, b)), ref, places=8)

    def test_prior_fit_recovers_planted_beta(self):
        for seed, (a, b) in enumerate(((2.0, 5.0), (1.0, 1.0), (6.0, 3.0))):
            rng = np.random.default_rng(seed)
            p = rng.beta(a, b, 3000)
            n = 1 + rng.poisson(9, 3000)
            k = rng.binomial(n, p)
            ah, bh = tool.fit_beta_prior(k, n)
            self.assertAlmostEqual(ah / (ah + bh), a / (a + b), delta=0.03)
            self.assertLess(abs(np.log((ah + bh) / (a + b))), 0.35)

    def test_shrinkage_beats_raw_fraction(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            sim = tool.simulate_clones(500, rng)
            k, n, p = sim["k"], sim["n_late"], sim["p"]
            a, b = tool.fit_beta_prior(k, n)
            eb = tool.posterior_mean(k, n, a, b)
            self.assertLess(np.mean((eb - p) ** 2), np.mean((k / n - p) ** 2))
            # shrinkage is stronger for small clones
            w = (n + 0.0) / (n + a + b)
            self.assertTrue(np.all(np.diff(w[np.argsort(n)]) >= -1e-12))

    def test_binomial_test_exact_values_and_null_calibration(self):
        self.assertAlmostEqual(tool.binom_test_two_sided(0, 4, 0.5), 0.125, places=12)
        self.assertAlmostEqual(tool.binom_test_two_sided(2, 4, 0.5), 1.0, places=12)
        self.assertAlmostEqual(tool.binom_test_two_sided(5, 5, 0.5), 0.0625, places=12)
        for seed in range(4):
            rng = np.random.default_rng(10 + seed)
            n = rng.integers(1, 30, 1500)
            k = rng.binomial(n, 0.3)
            pv = np.array([tool.binom_test_two_sided(int(a), int(b), 0.3) for a, b in zip(k, n)])
            # exact tests are conservative: at most alpha (plus Monte Carlo slack)
            for alpha in (0.05, 0.2):
                self.assertLess(np.mean(pv <= alpha), alpha + 0.02)

    def test_bh_and_detection_power_grow_with_clone_size(self):
        p = np.array([0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205, 0.212, 0.216])
        self.assertEqual(int(tool.bh_reject(p, 0.05).sum()), 2)
        for seed in range(3):
            rng = np.random.default_rng(seed)
            sim = tool.simulate_clones(600, rng)
            k, n = sim["k"], sim["n_late"]
            p0 = k.sum() / n.sum()
            pv = np.array([tool.binom_test_two_sided(int(a), int(b), p0) for a, b in zip(k, n)])
            flag = tool.bh_reject(pv, 0.1)
            strong = np.abs(sim["p"] - p0) > 0.35
            self.assertEqual(flag[n <= 3].sum(), 0)   # a 3-cell clone cannot reach p < 0.25
            self.assertGreater(flag[strong & (n >= 12)].mean(), 0.4)

    def test_counts_from_barcode_table(self):
        clones, counts = tool.clone_counts(np.array([5, 2, 5, 5, 9, 2]), np.array([0, 1, 1, 0, 1, 1]))
        np.testing.assert_array_equal(clones, [2, 5, 9])
        np.testing.assert_array_equal(counts, [[0, 2], [2, 1], [0, 1]])


if __name__ == "__main__":
    unittest.main()
