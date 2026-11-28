import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestConfoundedRegression(unittest.TestCase):
    def test_gap_shrinks_by_exactly_one_minus_r2_without_noise(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            n = 300
            t = (rng.random(n) < 0.3 + 0.1 * seed).astype(float)
            c = rng.uniform(0.5, 3) * t + rng.normal(0, 1, n)
            a = rng.normal(0, 2, 7)
            b = rng.normal(0, 2, 7)
            Y = 1.0 + np.outer(t, a) + np.outer(c, b)
            res, _ = tool.regress_out(Y, tool.design(c), remove=[1])
            r2 = tool.r2_type_covariate(t, c)
            self.assertTrue(np.allclose(tool.type_gap(res, t), a * (1 - r2), atol=1e-9))

    def test_type_in_design_keeps_gap_and_removes_covariate_exactly_without_noise(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            t = (rng.random(200) < 0.5).astype(float)
            c = 2.0 * t + rng.normal(0, 1, 200)
            a, b = rng.normal(0, 1, 5), rng.normal(0, 1, 5)
            Y = np.outer(t, a) + np.outer(c, b)
            res, beta = tool.regress_out(Y, tool.design(c, t), remove=[1])
            self.assertTrue(np.allclose(beta[1], b) and np.allclose(beta[2], a))
            self.assertTrue(np.allclose(res, np.outer(t, a)))

    def test_noisy_sweep_matches_prediction_and_joint_model_is_unbiased(self):
        for seed in range(1, 5):
            for shift in (1.0, 3.0):
                out = tool.analyse(seed, shift)["type_gap_kept_fraction"]
                self.assertAlmostEqual(out["naive_regression"], out["predicted_1_minus_r2"], delta=0.08)
                self.assertAlmostEqual(out["type_in_design"], 1.0, delta=0.12)
                self.assertLess(out["naive_regression"], 0.9)

    def test_naive_covariate_coefficient_absorbs_biology(self):
        # closed form: slope of y on c alone = b + a * cov(t, c) / var(c)
        for seed in range(4):
            Y, t, c, a, b = tool.simulate(seed, 2.0)
            _, beta = tool.regress_out(Y, tool.design(c), remove=[1])
            pred = b + a * np.cov(t, c)[0, 1] / np.var(c, ddof=1)
            self.assertLess(np.abs(beta[1] - pred).mean(), 0.06)

    def test_no_confounding_no_loss(self):
        for seed in range(3):
            Y, t, c, a, b = tool.simulate(seed, 0.0)
            res, _ = tool.regress_out(Y, tool.design(c), remove=[1])
            g = tool.type_gap(res, t)[a > 0].mean()
            self.assertAlmostEqual(g, 1.0, delta=0.1)

    def test_affine_rescaling_of_covariate_gives_same_residuals(self):
        Y, t, c, *_ = tool.simulate(2, 1.5)
        r1, _ = tool.regress_out(Y, tool.design(c), remove=[1])
        r2, _ = tool.regress_out(Y, tool.design(3.0 * c - 5.0), remove=[1])
        self.assertTrue(np.allclose(r1 - r1.mean(0), r2 - r2.mean(0)))

    def test_rank_deficient_design_raises(self):
        t = np.r_[np.zeros(10), np.ones(10)]
        with self.assertRaises(ValueError):
            tool.regress_out(np.zeros((20, 2)), tool.design(4 * t + 1, t), remove=[1])


if __name__ == "__main__":
    unittest.main()
