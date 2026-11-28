import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_133_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestBatchDesign(unittest.TestCase):
    def test_adjusted_equals_fixed_effect_ols(self):
        rng = np.random.default_rng(0)
        B = 4
        n1, n0 = rng.integers(5, 40, B), rng.integers(5, 40, B)
        batch = rng.normal(size=B)
        rows, y = [], []
        for b in range(B):
            for arm, n in ((1, n1[b]), (0, n0[b])):
                yy = batch[b] + 0.7 * arm + rng.normal(0, 1, n)
                y += list(yy)
                for _ in range(n):
                    r = np.zeros(B + 1)
                    r[b], r[B] = 1, arm
                    rows.append(r)
        coef = np.linalg.lstsq(np.array(rows), np.array(y), rcond=None)[0][B]
        m1 = np.array([np.mean([y[i] for i, r in enumerate(rows) if r[b] == 1 and r[B] == 1]) for b in range(B)])
        m0 = np.array([np.mean([y[i] for i, r in enumerate(rows) if r[b] == 1 and r[B] == 0]) for b in range(B)])
        self.assertAlmostEqual(tool.adjusted_effect(n1, n0, m1, m0), coef, places=8)

    def test_naive_equals_adjusted_when_arms_are_proportional(self):
        rng = np.random.default_rng(1)
        n0 = np.array([30, 10, 20, 40])
        n1 = 3 * n0
        m1, m0 = rng.normal(size=4), rng.normal(size=4)
        self.assertAlmostEqual(tool.naive_effect(n1, n0, m1, m0), tool.adjusted_effect(n1, n0, m1, m0), places=10)

    def test_naive_bias_sd_matches_monte_carlo(self):
        p = np.full(4, 0.25)
        c = np.array([0.7, 0.1, 0.1, 0.1])
        r = tool.evaluate("x", p, c, n_pert=4000, n_ctrl=4000, sigma_batch=1.0, reps=800, seed=2)
        self.assertAlmostEqual(r["naive_rmse"], r["predicted_naive_bias_sd"], delta=0.06)

    def test_adjusted_is_unbiased_even_in_skewed_design(self):
        rng = np.random.default_rng(3)
        p, c = np.full(4, 0.25), np.array([0.7, 0.1, 0.1, 0.1])
        est = []
        for _ in range(500):
            b = rng.normal(0, 1, 4)
            n1, n0 = tool.allocate(600, 600, p, c, rng)
            m1, m0 = tool.simulate_effect_data(rng, n1, n0, b, delta=0.4)
            est.append(tool.adjusted_effect(n1, n0, m1, m0))
        self.assertAlmostEqual(float(np.nanmean(est)), 0.4, delta=0.03)

    def test_within_batch_se_formula(self):
        p = np.full(4, 0.25)
        self.assertAlmostEqual(tool.within_batch_se(p, p, 600, 600), 1 / np.sqrt(300), places=10)
        one = np.array([1.0, 0, 0, 0])
        self.assertAlmostEqual(tool.within_batch_se(p, one, 600, 600), 1 / np.sqrt(150 * 600 / 750), places=10)
        self.assertEqual(tool.within_batch_se(np.array([0, 1.0]), np.array([1.0, 0]), 10, 10), float("inf"))

    def test_design_ranking_over_seeds(self):
        p = np.full(4, 0.25)
        skewed, one_batch = np.array([0.7, 0.1, 0.1, 0.1]), np.array([1.0, 0, 0, 0])
        for seed in range(4):
            even = tool.evaluate("a", p, p, seed=seed)
            skew = tool.evaluate("b", p, skewed, seed=seed)
            one = tool.evaluate("c", p, one_batch, seed=seed)
            self.assertLess(even["naive_rmse"], skew["naive_rmse"])
            self.assertLess(skew["naive_rmse"], one["naive_rmse"])
            self.assertGreater(skew["naive_rmse"], 4 * skew["within_batch_rmse"])
            # the within-batch estimate pays in variance when the arms are unbalanced
            self.assertLess(even["within_batch_rmse"], one["within_batch_rmse"])
            for r in (even, skew, one):
                self.assertAlmostEqual(r["within_batch_rmse"], r["predicted_within_batch_se"],
                                       delta=0.2 * r["predicted_within_batch_se"])

if __name__ == "__main__":
    unittest.main()
