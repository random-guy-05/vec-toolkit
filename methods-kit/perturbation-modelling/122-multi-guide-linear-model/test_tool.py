import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_122_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestMultiGuide(unittest.TestCase):
    def test_regression_recovers_effects_naive_is_biased(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            Y, calls, depth, B = tool.simulate(rng)
            coef, se, _ = tool.fit_ols(Y, tool.design_matrix(calls, depth))
            est = coef[1:7]
            self.assertLess(np.abs(est - B).mean(), 0.05)
            naive = tool.naive_contrast(Y, calls)
            # guide 1 inherits about -0.65 of guide 0's effect on genes 0-4 under the naive contrast
            self.assertLess(naive[1, :5].mean(), -0.4)
            self.assertLess(abs(est[1, :5].mean()), 0.06)

    def test_z_scores_calibrated_under_null(self):
        zs = []
        for seed in range(6):
            rng = np.random.default_rng(100 + seed)
            Y, calls, depth, B = tool.simulate(rng)
            coef, se, _ = tool.fit_ols(Y, tool.design_matrix(calls, depth))
            zs.append((coef[1:7] / se[1:7])[B == 0])
        z = np.concatenate(zs)
        self.assertAlmostEqual(float(np.mean(np.abs(z) > 1.96)), 0.05, delta=0.02)
        self.assertAlmostEqual(float(z.std()), 1.0, delta=0.06)

    def test_matches_lstsq_and_intercept_shift(self):
        rng = np.random.default_rng(3)
        Y, calls, depth, _ = tool.simulate(rng, n=500)
        X = tool.design_matrix(calls, depth)
        B, _, _ = tool.fit_ols(Y, X)
        self.assertTrue(np.allclose(B, np.linalg.lstsq(X, Y, rcond=None)[0], atol=1e-8))
        B2, _, _ = tool.fit_ols(Y + 10.0, X)
        self.assertTrue(np.allclose(B2[1:], B[1:], atol=1e-8))
        self.assertTrue(np.allclose(B2[0], B[0] + 10.0, atol=1e-8))

    def test_ridge_shrinks(self):
        rng = np.random.default_rng(4)
        Y, calls, depth, _ = tool.simulate(rng, n=400)
        X = tool.design_matrix(calls, depth)
        b0, _, _ = tool.fit_ols(Y, X)
        b1, _, _ = tool.fit_ols(Y, X, ridge=200.0)
        self.assertLess(np.abs(b1[1:7]).sum(), np.abs(b0[1:7]).sum())

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertLess(out["mean_abs_error_all_effects"]["regression"], out["mean_abs_error_all_effects"]["naive"])


if __name__ == "__main__":
    unittest.main()
