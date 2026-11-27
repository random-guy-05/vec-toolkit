import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestSinkhorn(unittest.TestCase):
    def test_marginals_and_nonnegativity(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, Y = tool.sample_ellipsoid(rng, 120), tool.sample_ellipsoid(rng, 90) + 15
            a = rng.random(120) + 0.5
            a /= a.sum()
            res = tool.sinkhorn(X, Y, 200.0, a=a, tol=1e-9)
            self.assertTrue(np.allclose(res["P"].sum(1), a, atol=1e-8))
            self.assertTrue(np.allclose(res["P"].sum(0), 1 / 90, atol=1e-8))
            self.assertGreaterEqual(res["P"].min(), 0.0)

    def test_divergence_of_translation_is_exact(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.sample_ellipsoid(rng, 120)
            v = rng.normal(0, 15, 3)
            for eps in (50.0, 800.0):
                S = tool.sinkhorn_divergence(X, X + v, eps, tol=1e-8)
                self.assertAlmostEqual(S / (v @ v), 1.0, places=5)
                raw = tool.sinkhorn(X, X + v, eps, tol=1e-8)["ot"]
                bias = tool.sinkhorn(X, X, eps, tol=1e-8)["ot"]
                self.assertGreater(bias, 0.0)  # raw cost of a cloud to itself is not zero
                self.assertAlmostEqual((raw - bias) / (v @ v), 1.0, places=5)

    def test_divergence_zero_on_self_and_symmetric(self):
        rng = np.random.default_rng(5)
        X, Y = tool.sample_ellipsoid(rng, 100), tool.sample_ellipsoid(rng, 100) * 1.1
        self.assertAlmostEqual(tool.sinkhorn_divergence(X, X, 300.0), 0.0, places=6)
        self.assertAlmostEqual(tool.sinkhorn_divergence(X, Y, 300.0, tol=1e-8),
                               tool.sinkhorn_divergence(Y, X, 300.0, tol=1e-8), places=5)

    def test_epsilon_limits(self):
        rng = np.random.default_rng(1)
        X = tool.sample_ellipsoid(rng, 150)
        T, _ = tool.barycentric_map(X, X, 1.0)  # tiny eps on identical clouds -> identity
        self.assertLess(np.abs(T - X).max(), 1e-3)
        Y = tool.sample_ellipsoid(rng, 150)
        T, _ = tool.barycentric_map(X, Y, 1e7)  # huge eps -> everything maps to the mean
        self.assertLess(np.linalg.norm(T - Y.mean(0), axis=1).max(), 2.0)

    def test_u_shaped_error_and_monotone_shrinkage(self):
        for seed in range(2):
            rng = np.random.default_rng(20 + seed)
            res = tool.matching_experiment(rng, n=200, eps_grid=(20.0, 1280.0, 20480.0))["by_eps_um2"]
            e = [res[k]["rms_map_error_um"] for k in ("eps_20", "eps_1280", "eps_20480")]
            s = [res[k]["spread_ratio_T_over_Y"] for k in ("eps_20", "eps_1280", "eps_20480")]
            self.assertLess(e[1], e[0])
            self.assertLess(e[1], e[2])
            self.assertTrue(s[0] > s[1] > s[2])


if __name__ == "__main__":
    unittest.main()
