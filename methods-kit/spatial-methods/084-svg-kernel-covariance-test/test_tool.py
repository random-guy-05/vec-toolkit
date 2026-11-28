import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("spatial_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _field(coords, rng, ell):
    """Smooth random field via random Fourier features (approximate Gaussian process)."""
    w = rng.normal(0, 1 / ell, (60, 2))
    b = rng.uniform(0, 2 * np.pi, 60)
    return np.sqrt(2 / 60) * (np.cos(coords @ w.T + b) @ rng.normal(size=60))


class TestKernelTest(unittest.TestCase):
    def test_imhof_closed_forms(self):
        x = np.array([0.5, 2.0, 7.0])
        self.assertTrue(np.allclose(tool.WeightedChi2(np.array([1.0, 1.0])).sf(x), np.exp(-x / 2), atol=2e-5))
        one = tool.WeightedChi2(np.ones(4)).sf(x)       # chi2 with 4 df
        self.assertTrue(np.allclose(one, np.exp(-x / 2) * (1 + x / 2), atol=2e-5))

    def test_imhof_matches_monte_carlo_for_unequal_weights(self):
        rng = np.random.default_rng(0)
        lam = np.array([8.0, 3.0, 1.0, 0.5, 0.2, 0.05] + [0.01] * 20)
        sims = (rng.normal(size=(300000, len(lam))) ** 2) @ lam
        xs = np.quantile(sims, [0.3, 0.8, 0.95, 0.995])
        mc = np.array([np.mean(sims > v) for v in xs])
        self.assertTrue(np.allclose(tool.WeightedChi2(lam).sf(xs), mc, atol=0.003))

    def test_statistic_matches_direct_formula(self):
        rng = np.random.default_rng(1)
        coords = rng.random((60, 2))
        y = rng.normal(size=(60, 1))
        c = rng.normal(size=(60, 1))
        _, Q = tool.kernel_score_test(y, coords, 0.2, c)
        X = np.column_stack([np.ones(60), c[:, 0]])
        e = y[:, 0] - X @ np.linalg.lstsq(X, y[:, 0], rcond=None)[0]
        direct = e @ tool.gaussian_kernel(coords, 0.2) @ e / (e @ e / 58)
        self.assertAlmostEqual(float(Q[0]), float(direct), places=8)

    def test_null_calibration_across_seeds(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            coords = rng.random((200, 2))
            Y = rng.normal(size=(200, 400)) * rng.uniform(0.2, 5, 400) + rng.normal(0, 3, 400)
            for ell in (0.08, 0.3):
                p, _ = tool.kernel_score_test(Y, coords, ell)
                self.assertAlmostEqual(float(np.mean(p < 0.05)), 0.05, delta=0.03)
                self.assertAlmostEqual(float(np.mean(p)), 0.5, delta=0.06)

    def test_planted_pattern_detected_and_scale_shift_invariant(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            coords = rng.random((250, 2))
            f = _field(coords, rng, 0.2)
            y = (0.5 * f / f.std() + rng.normal(0, 0.5, 250))[:, None]
            P, comb = tool.svg_test(y, coords, [0.05, 0.15, 0.4])
            self.assertLess(comb[0], 1e-3)
            P2, comb2 = tool.svg_test(7.0 * y + 100.0, coords, [0.05, 0.15, 0.4])
            self.assertTrue(np.allclose(P, P2, rtol=1e-6, atol=1e-9))

    def test_covariate_absorbs_technical_gradient(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            coords = rng.random((250, 2))
            lib = 0.8 * (coords[:, 0] - 0.5) + rng.normal(0, 0.1, 250)
            Y = rng.normal(0, 0.5, (250, 60)) + 1.0 * lib[:, None]
            _, without = tool.svg_test(Y, coords, [0.1, 0.3])
            _, within = tool.svg_test(Y, coords, [0.1, 0.3], lib[:, None])
            self.assertGreater(np.mean(without < 0.05), 0.9)
            self.assertLess(np.mean(within < 0.05), 0.2)

    def test_cauchy_combination(self):
        self.assertAlmostEqual(float(tool.cauchy_combination(np.array([0.5, 0.5]))), 0.5, places=12)
        self.assertAlmostEqual(float(tool.cauchy_combination(np.array([0.03]))), 0.03, places=10)
        a = tool.cauchy_combination(np.array([1e-6, 0.9, 0.9]))
        b = tool.cauchy_combination(np.array([1e-3, 0.9, 0.9]))
        self.assertLess(float(a), float(b))
        self.assertLess(float(a), 1e-4)


if __name__ == "__main__":
    unittest.main()
