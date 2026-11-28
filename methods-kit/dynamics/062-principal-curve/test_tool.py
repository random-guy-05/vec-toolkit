import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestPrincipalCurve(unittest.TestCase):
    def test_recovers_planted_arc(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X, th = tool.noisy_arc(500, rng, 0.07)
            fit = tool.principal_curve(X)
            K = fit["knots"]
            err = np.abs(np.hypot(K[:, 0], K[:, 1]) - 1.0)
            self.assertLess(err.mean(), 0.04)
            self.assertGreater(abs(tool.spearman(fit["lam"], th)), 0.98)
            self.assertAlmostEqual(fit["length"], np.pi, delta=0.25)

    def test_beats_straight_line(self):
        rng = np.random.default_rng(1)
        X, th = tool.noisy_arc(500, rng, 0.07)
        fit = tool.principal_curve(X)
        mu = X.mean(0)
        vt = np.linalg.svd(X - mu, full_matrices=False)[2]
        line = (((X - mu) - ((X - mu) @ vt[0])[:, None] * vt[0]) ** 2).sum()
        self.assertLess(fit["sse_history"][-1], 0.2 * line)

    def test_residual_near_noise_floor(self):
        rng = np.random.default_rng(2)
        X, _ = tool.noisy_arc(800, rng, 0.05)
        fit = tool.principal_curve(X)
        ratio = fit["sse_history"][-1] / (800 * 0.05 ** 2)
        self.assertTrue(0.9 < ratio < 1.6, ratio)

    def test_straight_data_gives_straight_curve(self):
        rng = np.random.default_rng(3)
        t = rng.random(300)
        X = np.c_[t * 4, t * 2] + rng.normal(0, 0.05, (300, 2))
        fit = tool.principal_curve(X)
        K = fit["knots"]
        # points on the fitted curve are nearly collinear
        c = K - K.mean(0)
        s = np.linalg.svd(c, compute_uv=False)
        self.assertLess(s[1] / s[0], 0.03)

    def test_projection_exact_on_polyline(self):
        P = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0]])
        X = np.array([[0.5, 0.3], [1.4, 0.5], [-1.0, 0.0]])
        arc, d2, pr = tool.project_to_polyline(X, P)
        np.testing.assert_allclose(arc, [0.5, 1.5, 0.0])
        np.testing.assert_allclose(d2, [0.09, 0.16, 1.0])

    def test_local_linear_reproduces_line(self):
        x = np.sort(np.random.default_rng(0).random(200))
        Y = np.c_[2 * x + 1, -3 * x]
        out = tool.local_linear(x, Y, np.array([0.0, 0.5, 1.0]), 0.1)
        np.testing.assert_allclose(out, np.c_[2 * np.array([0, .5, 1]) + 1, -3 * np.array([0, .5, 1])], atol=1e-6)

if __name__ == "__main__":
    unittest.main()
