import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("spatial_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestGPLR(unittest.TestCase):
    def test_eigenbasis_llr_matches_dense_likelihood(self):
        rng = np.random.default_rng(0)
        n = 30
        coords = rng.random((n, 2))
        y = rng.normal(size=(n, 1)) + coords[:, :1]
        l, delta = 0.3, 2.5
        got = tool.gp_lr_scan(y, coords, [l], [delta])[0, 0, 0]
        B = tool.mean_free_basis(n)
        z = B.T @ y[:, 0]
        C = delta * B.T @ tool.sq_exp_kernel(coords, l) @ B + np.eye(n - 1)
        m = n - 1
        s2 = z @ np.linalg.solve(C, z) / m
        ll1 = -0.5 * (m * np.log(2 * np.pi * s2) + np.linalg.slogdet(C)[1] + m)
        s0 = z @ z / m
        ll0 = -0.5 * (m * np.log(2 * np.pi * s0) + m)
        self.assertAlmostEqual(float(got), float(2 * (ll1 - ll0)), places=8)

    def test_scale_shift_invariance_and_nonnegative(self):
        rng = np.random.default_rng(1)
        coords = rng.random((80, 2))
        Y = rng.normal(size=(80, 5))
        L, D = [0.1, 0.3], np.logspace(-1, 2, 8)
        a = tool.best_fit(tool.gp_lr_scan(Y, coords, L, D), L, D)[0]
        b = tool.best_fit(tool.gp_lr_scan(5.0 * Y + 3.0, coords, L, D), L, D)[0]
        self.assertTrue(np.allclose(a, b, atol=1e-8))
        self.assertTrue(np.all(a >= 0))

    def test_length_scale_recovered(self):
        lengths = np.geomspace(0.04, 0.45, 9)
        deltas = np.logspace(-1, 2.5, 20)
        ratios = []
        for seed in range(4):
            rng = np.random.default_rng(seed)
            coords = rng.random((300, 2))
            for ell in (0.08, 0.2):
                Y = np.array([tool.random_field(coords, ell, rng) + rng.normal(size=300) for _ in range(6)]).T
                _, ls, _, _ = tool.best_fit(tool.gp_lr_scan(Y, coords, lengths, deltas), lengths, deltas)
                ratios.append(np.exp(np.mean(np.log(ls / ell))))
        self.assertTrue(0.6 < np.exp(np.mean(np.log(ratios))) < 1.7, ratios)
        self.assertTrue(all(0.4 < r < 2.5 for r in ratios), ratios)

    def test_fraction_of_spatial_variance_and_monotone_llr(self):
        rng = np.random.default_rng(2)
        coords = rng.random((300, 2))
        f = tool.random_field(coords, 0.2, rng)
        e = rng.normal(size=300)
        L, D = [0.2], np.logspace(-2, 2, 40)
        prev = -1
        for amp in (0.0, 0.5, 1.0, 2.0):
            llr, _, _, fsv = tool.best_fit(tool.gp_lr_scan((amp * f + e)[:, None], coords, L, D), L, D)
            self.assertGreaterEqual(llr[0], prev - 1e-9)
            prev = llr[0]
        self.assertTrue(0.5 < fsv[0] < 0.95, fsv)        # amp 2 => true spatial share 0.8

    def test_null_calibration_chi2_not_wildly_off_and_empirical_exact(self):
        lengths = np.geomspace(0.05, 0.4, 5)
        deltas = np.logspace(-1, 2, 12)
        for seed in range(3):
            rng = np.random.default_rng(seed)
            coords = rng.random((150, 2))
            a = tool.best_fit(tool.gp_lr_scan(rng.normal(size=(150, 1000)), coords, lengths, deltas), lengths, deltas)[0]
            b = tool.best_fit(tool.gp_lr_scan(rng.normal(size=(150, 1000)), coords, lengths, deltas), lengths, deltas)[0]
            self.assertLess(np.mean(tool.chi2_p(b) < 0.05), 0.15)
            self.assertAlmostEqual(float(np.mean(tool.empirical_p(b, a) < 0.05)), 0.05, delta=0.03)
            self.assertGreaterEqual(float(tool.empirical_p(np.array([1e9]), a)[0]), 1 / 1001 - 1e-12)

    def test_chi2_mixture_values(self):
        self.assertAlmostEqual(float(tool.chi2_p(np.array([0.0]))[0]), 1.0)
        self.assertAlmostEqual(float(tool.chi2_p(np.array([3.841458820694124]))[0]), 0.025, places=6)


if __name__ == "__main__":
    unittest.main()
