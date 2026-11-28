import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestVST(unittest.TestCase):
    def test_pmf_is_a_negative_binomial(self):
        for mu, a in ((0.5, 0.1), (5.0, 0.3), (60.0, 0.05)):
            k, p = tool.nb_pmf(mu, a)
            self.assertAlmostEqual(p.sum(), 1.0, places=10)
            m = (k * p).sum()
            self.assertAlmostEqual(m, mu, delta=1e-6 * max(1, mu))
            self.assertAlmostEqual((p * (k - m) ** 2).sum(), mu + a * mu * mu, delta=1e-5 * (mu + a * mu * mu))

    def test_exact_variance_matches_simulation(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            mu, a = 12.0, 0.2
            x = rng.poisson(mu * rng.gamma(1 / a, a, 200000)).astype(float)
            for f in (tool.log1p_transform, lambda z: tool.acosh_vst(z, a), lambda z: tool.shifted_log(z, a)):
                self.assertAlmostEqual(f(x).var(), tool.exact_variance(f, mu, a), delta=0.03 * tool.exact_variance(f, mu, a))

    def test_acosh_derivative_is_inverse_sd(self):
        a = 0.2
        x = np.array([1.0, 7.0, 40.0, 300.0])
        h = 1e-5
        d = (tool.acosh_vst(x + h, a) - tool.acosh_vst(x - h, a)) / (2 * h)
        self.assertTrue(np.allclose(d, 1 / np.sqrt(x + a * x * x), rtol=1e-5))

    def test_poisson_limit_is_square_root(self):
        x = np.array([0.0, 1.0, 9.0, 100.0])
        self.assertTrue(np.allclose(tool.acosh_vst(x, 1e-9), 2 * np.sqrt(x), rtol=1e-3, atol=1e-3))

    def test_acosh_variance_near_one_for_large_means_and_small_alpha(self):
        self.assertAlmostEqual(tool.exact_variance(lambda x: tool.acosh_vst(x, 0.002), 500.0, 0.002), 1.0, delta=0.01)
        self.assertAlmostEqual(tool.exact_variance(lambda x: tool.acosh_vst(x, 0.1), 300.0, 0.1), 1.0, delta=0.1)

    def test_log1p_variance_depends_on_mean_more_than_acosh(self):
        out = tool.run_demo(1)
        s = out["max_over_min_variance"]
        self.assertGreater(s["mu_ge_3"]["log1p"], 2.0)
        self.assertLess(s["all_means"]["acosh"], s["all_means"]["log1p"])
        self.assertLess(s["all_means"]["acosh"], s["all_means"]["shifted_log"])
        self.assertEqual(s["all_means"]["pearson_residual"], 1.0)

    def test_zero_maps_to_zero(self):
        self.assertEqual(float(tool.acosh_vst(0, 0.3)), 0.0)
        self.assertEqual(float(tool.shifted_log(0, 0.3)), 0.0)
        self.assertEqual(float(tool.log1p_transform(0)), 0.0)

    def test_unequal_depth_hurts_normalised_transforms_but_not_residual_with_true_depth(self):
        for seed in range(3):
            eq = tool.simulate_with_depth(seed, 30.0, 0.1, 0.0, n=20000)
            un = tool.simulate_with_depth(seed, 30.0, 0.1, 0.5, n=20000)
            self.assertGreater(un["acosh"], eq["acosh"] + 0.02)
            self.assertAlmostEqual(un["pearson_residual_true_depth"], 1.0, delta=0.06)


if __name__ == "__main__":
    unittest.main()
