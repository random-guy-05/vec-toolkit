import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestThinning(unittest.TestCase):
    def test_thinned_poisson_is_poisson_with_scaled_mean(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            mu = 3.0 + seed
            X = rng.poisson(mu, (40000, 1))
            X = np.c_[X, np.full((40000, 1), 100)]               # second gene sets the total
            tot = X.sum(1)
            target = int(tot.min() * 0.5)
            Xt, ok = tool.binomial_thin(X, target, rng)
            p = target / tot
            # each cell has its own p; check the first gene against the cell-wise expectation
            resid = Xt[:, 0] - p * X[:, 0]
            self.assertTrue(ok.all())
            self.assertAlmostEqual(resid.mean(), 0.0, delta=0.02)
            y = rng.binomial(rng.poisson(mu, 200000), 0.4)
            self.assertAlmostEqual(y.mean(), 0.4 * mu, delta=0.03)
            self.assertAlmostEqual(y.var() / y.mean(), 1.0, delta=0.03)

    def test_thinning_keeps_negative_binomial_shape(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            theta, m, p = 4.0, 20.0, 0.25
            x = rng.poisson(rng.gamma(theta, m / theta, 300000))
            y = rng.binomial(x, p)
            theta_hat = y.mean() ** 2 / (y.var() - y.mean())
            self.assertAlmostEqual(theta_hat, theta, delta=0.25)

    def test_exact_downsampling_hits_target_and_is_unbiased(self):
        rng = np.random.default_rng(0)
        X = rng.poisson(5.0, (30, 25))
        X[0] = 0
        X[0, 0] = 3                                             # a cell below the target
        target = 60
        Xd, ok = tool.downsample_exact(X, target, rng)
        self.assertFalse(ok[0])
        self.assertTrue(np.array_equal(Xd[0], X[0]))
        self.assertTrue(np.all(Xd[ok].sum(1) == target))
        self.assertTrue(np.all(Xd <= X))
        reps = np.mean([tool.downsample_exact(X[1:3], target, np.random.default_rng(s))[0] for s in range(800)], 0)
        expect = X[1:3] * target / X[1:3].sum(1, keepdims=True)
        self.assertLess(np.abs(reps - expect).max(), 0.35)

    def test_pmf_sums_to_one_and_closed_form_matches_simulation(self):
        for theta in (None, 5.0):
            k = np.arange(400)
            self.assertAlmostEqual(float(tool.count_pmf(k, 12.0, theta).sum()), 1.0, places=8)
        rng = np.random.default_rng(3)
        for level, depth in ((2.0, 1500), (10.0, 4000)):
            m = level * depth / 1e4
            x = rng.poisson(rng.gamma(20.0, m / 20.0, 400000))
            mc = np.log1p(x * 1e4 / depth).mean()
            self.assertAlmostEqual(mc, tool.expected_log_norm(level, depth, theta=20.0), delta=0.005)

    def test_log_normalised_mean_depends_on_depth_and_converges_at_high_level(self):
        for level in (0.5, 2.0, 5.0):
            lo, hi = tool.expected_log_norm(level, 1000), tool.expected_log_norm(level, 8000)
            self.assertGreater(hi - lo, 0.05)
            self.assertLess(hi, np.log1p(level))                # Jensen: below log1p of the level
        gap_hi = tool.expected_log_norm(500.0, 8000) - tool.expected_log_norm(500.0, 1000)
        self.assertLess(gap_hi, 0.01)

    def test_thinning_removes_spurious_differences_across_seeds(self):
        for seed in range(1, 4):
            out = tool.compare(seed)
            ln, th = out["log_normalise"], out["thin_to_min_depth_then_log1p"]
            self.assertGreater(ln["false_calls_null_genes"], 200)
            self.assertLessEqual(th["false_calls_null_genes"], 5)
            self.assertLess(th["null_genes_mean_z2"], 2.0)
            self.assertGreater(out["depth_bias_null_genes"]["corr_observed_vs_closed_form"], 0.8)


if __name__ == "__main__":
    unittest.main()
