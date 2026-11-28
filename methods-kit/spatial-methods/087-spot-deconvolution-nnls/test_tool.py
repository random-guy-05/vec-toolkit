import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("spatial_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)
import itertools


def brute_nnls(A, b):
    """Enumerate every support, solve unconstrained LS on it, keep the feasible best."""
    n = A.shape[1]
    best, bx = np.inf, None
    for r in range(n + 1):
        for sup in itertools.combinations(range(n), r):
            x = np.zeros(n)
            if r:
                x[list(sup)] = np.linalg.lstsq(A[:, list(sup)], b, rcond=None)[0]
            if np.all(x >= -1e-12):
                res = np.sum((A @ x - b) ** 2)
                if res < best - 1e-14:
                    best, bx = res, x
    return bx


class TestNNLS(unittest.TestCase):
    def test_matches_brute_force_over_all_supports(self):
        for seed in range(20):
            rng = np.random.default_rng(seed)
            A = rng.normal(size=(12, 5))
            b = rng.normal(size=12)
            x = tool.nnls(A, b)
            self.assertTrue(np.allclose(A @ x, A @ brute_nnls(A, b), atol=1e-8))
            self.assertTrue(np.allclose(x, brute_nnls(A, b), atol=1e-7))

    def test_kkt_conditions(self):
        for seed in range(10):
            rng = np.random.default_rng(seed)
            A = np.abs(rng.normal(size=(40, 9)))
            b = A @ np.maximum(rng.normal(size=9), 0) + rng.normal(0, 0.3, 40)
            x = tool.nnls(A, b)
            w = A.T @ (b - A @ x)
            self.assertTrue(np.all(x >= 0))
            self.assertTrue(np.all(w <= 1e-8))
            self.assertTrue(np.all(np.abs(w[x > 0]) < 1e-8))

    def test_exact_recovery_without_noise(self):
        rng = np.random.default_rng(0)
        A = np.abs(rng.normal(size=(30, 6)))
        x0 = np.array([0.5, 0, 0.2, 0, 0.3, 0])
        self.assertTrue(np.allclose(tool.nnls(A, A @ x0), x0, atol=1e-9))

    def test_proportions_on_simplex_and_better_than_clipped_ols(self):
        wins = 0
        for seed in range(5):
            rng = np.random.default_rng(seed)
            S = tool.make_reference(250, 8, rng)
            Y, P = tool.simulate_spots(S, 150, 800, rng)
            pw, _ = tool.deconvolve(Y, S)
            po, neg = tool.ols_proportions(Y, S)
            self.assertTrue(np.allclose(pw.sum(1), 1) and np.all(pw >= 0))
            self.assertGreater(neg, 0.05)
            wins += tool.rmse(pw, P) < tool.rmse(po, P)
            self.assertLess(tool.rmse(pw, P), 0.08)
        self.assertEqual(wins, 5)

    def test_weighting_helps_on_poisson_data(self):
        better = 0
        for seed in range(6):
            rng = np.random.default_rng(10 + seed)
            S = tool.make_reference(300, 8, rng)
            Y, P = tool.simulate_spots(S, 200, 600, rng)
            better += tool.rmse(tool.deconvolve(Y, S)[0], P) < tool.rmse(tool.deconvolve(Y, S, weighted=False)[0], P)
        self.assertGreaterEqual(better, 5)

    def test_error_falls_with_depth_and_rises_with_collinearity(self):
        rng = np.random.default_rng(3)
        S = tool.make_reference(300, 8, rng)
        errs = []
        for depth in (200, 2000, 20000):
            Y, P = tool.simulate_spots(S, 200, depth, rng)
            errs.append(tool.rmse(tool.deconvolve(Y, S)[0], P))
        self.assertTrue(errs[0] > errs[1] > errs[2])
        e = []
        for mix in (0.0, 0.95):
            S2 = S.copy()
            S2[:, 7] = (1 - mix) * S[:, 7] + mix * S[:, 6]
            S2 /= S2.sum(0, keepdims=True)
            Y, P = tool.simulate_spots(S2, 200, 2000, rng)
            e.append(np.abs(tool.deconvolve(Y, S2)[0][:, 7] - P[:, 7]).mean())
        self.assertGreater(e[1], 2 * e[0])


if __name__ == "__main__":
    unittest.main()
