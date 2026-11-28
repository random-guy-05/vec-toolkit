import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("devmodels_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestGradient(unittest.TestCase):
    def test_fitted_decay_length_is_sqrt_D_over_k(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            D, k = rng.uniform(5, 50), rng.uniform(0.005, 0.05)
            lam = np.sqrt(D / k)
            x, c = tool.steady_state_numeric(D, k, 1.0, 12 * lam, 480)
            fit, _ = tool.fit_decay_length(x, c, 0.3 * lam, 5 * lam)
            self.assertAlmostEqual(fit / lam, 1.0, delta=0.005)

    def test_matches_cosh_solution_and_is_second_order(self):
        D, k, L = 10.0, 0.1, 60.0
        errs = []
        for n in (50, 100, 200):
            x, c = tool.steady_state_numeric(D, k, 1.0, L, n)
            errs.append(np.max(np.abs(c - tool.steady_state_analytic(x, D, k, 1.0, L))))
        self.assertLess(errs[-1], 1e-4)
        self.assertAlmostEqual(errs[0] / errs[1], 4.0, delta=0.5)
        self.assertAlmostEqual(errs[1] / errs[2], 4.0, delta=0.5)

    def test_explicit_scheme_reaches_steady_state(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            D, k = rng.uniform(5, 30), rng.uniform(0.02, 0.1)
            lam = np.sqrt(D / k)
            L = 10 * lam
            _, c, _, dt = tool.explicit_simulation(D, k, 1.0, L, 100, 10.0 / k)
            _, cs = tool.steady_state_numeric(D, k, 1.0, L, 100)
            self.assertLess(np.max(np.abs(c - cs)), 2e-3)
            self.assertGreaterEqual(c.min(), -1e-12)           # maximum principle
            self.assertLessEqual(c.max(), 1.0 + 1e-9)

    def test_stability_limit(self):
        D, k, L, n = 10.0, 0.05, 20.0, 80
        dx = L / n
        ok = tool.explicit_simulation(D, k, 1.0, L, n, 50.0, cfl=0.45)[1]
        self.assertTrue(np.all(np.isfinite(ok)) and np.max(np.abs(ok)) <= 1.0 + 1e-9)
        # past the limit dt > 2 / (4 D / dx^2 + k) the highest mode grows without bound
        bad = tool.explicit_simulation(D, k, 1.0, L, n, 50.0, cfl=0.7)[1]
        self.assertTrue((not np.all(np.isfinite(bad))) or np.max(np.abs(bad)) > 10.0)
        self.assertLess(0.45 * dx ** 2 / D, 2.0 / (4 * D / dx ** 2 + k))

    def test_transient_matches_erfc_formula(self):
        D, k = 20.0, 0.02
        lam = np.sqrt(D / k)
        for t in (30.0, 100.0):
            x, c, _, _ = tool.explicit_simulation(D, k, 1.0, 12 * lam, 240, t)
            self.assertLess(np.max(np.abs(c - tool.transient_analytic(x, t, D, k, 1.0))), 0.02)

    def test_threshold_shift_is_lambda_ln_f(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            D, k = rng.uniform(5, 50), rng.uniform(0.005, 0.05)
            lam = np.sqrt(D / k)
            f = rng.uniform(1.5, 5)
            xa = tool.threshold_position(*tool.steady_state_numeric(D, k, 1.0, 12 * lam, 600), 0.05)
            xb = tool.threshold_position(*tool.steady_state_numeric(D, k, f, 12 * lam, 600), 0.05)
            self.assertAlmostEqual((xb - xa) / (lam * np.log(f)), 1.0, delta=0.01)

    def test_scaling_requires_k_tied_to_L(self):
        D, theta = 10.0, 0.05
        pos_scaled, pos_fixed = [], []
        for L in (40.0, 80.0, 160.0):
            lam = L / 8.0
            pos_scaled.append(tool.threshold_position(*tool.steady_state_numeric(D, D / lam ** 2, 1.0, L, 400), theta) / L)
            pos_fixed.append(tool.threshold_position(*tool.steady_state_numeric(D, D / 5.0 ** 2, 1.0, L, 400), theta) / L)
        self.assertLess(np.ptp(pos_scaled), 1e-3)
        self.assertGreater(np.ptp(pos_fixed), 0.1)

    def test_noisy_profile_fit_is_unbiased(self):
        D, k = 20.0, 0.02
        lam = np.sqrt(D / k)
        x, c = tool.steady_state_numeric(D, k, 1.0, 12 * lam, 240)
        for seed in range(3):
            rng = np.random.default_rng(seed)
            fits = np.array([tool.fit_decay_length(x, c * np.exp(rng.normal(0, 0.1, c.shape)), 0.3 * lam, 5 * lam)[0]
                             for _ in range(200)])
            se = fits.std(ddof=1) / np.sqrt(len(fits))
            self.assertLess(abs(fits.mean() - lam), 4 * se + 0.002 * lam)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertEqual(out["item"], "161-morphogen-gradient-decay-length")


if __name__ == "__main__":
    unittest.main()
