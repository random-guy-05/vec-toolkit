import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_135_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestVariability(unittest.TestCase):
    def test_dispersion_terms_average_is_moment_estimate(self):
        rng = np.random.default_rng(0)
        x = rng.poisson(rng.gamma(2.0, 1.5, (300, 5)))
        m, v0 = x.mean(0), x.var(0)
        np.testing.assert_allclose(tool.dispersion_terms(x).mean(0), v0 / m ** 2 - 1 / m, rtol=1e-10)
        n = len(x)
        np.testing.assert_allclose(tool.nb_dispersion(x, floor=-np.inf),
                                   (tool.dispersion_terms(x).mean(0) + 1 / m) * n / (n - 1) - 1 / m, rtol=1e-10)

    def test_dispersion_recovered_for_any_mean(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            for mu, phi in ((0.8, 0.0), (3.0, 0.3), (10.0, 0.6)):
                lam = rng.gamma(1 / phi, mu * phi, (20000, 1)) if phi > 0 else np.full((20000, 1), mu)
                x = rng.poisson(lam)
                self.assertAlmostEqual(float(tool.dispersion_terms(x).mean()), phi, delta=0.05)

    def test_brown_forsythe_ignores_location_and_scales_with_spread(self):
        rng = np.random.default_rng(1)
        a, b = rng.normal(0, 1, (500, 3)), rng.normal(0, 1, (500, 3))
        np.testing.assert_allclose(tool.brown_forsythe_t(a + 5.0, b), tool.brown_forsythe_t(a, b), atol=1e-12)
        self.assertTrue(np.all(tool.brown_forsythe_t(2.0 * a, b) > 5))

    def test_dispersion_test_calibrated_on_null_and_mean_only_genes(self):
        rates = []
        for seed in range(4):
            ctrl, pert, lab = tool.simulate(np.random.default_rng(seed), n_genes=(150, 10, 150))
            p = tool.dispersion_test(pert, ctrl)[3]
            rates.append([np.mean(p[lab == "null"] < 0.05), np.mean(p[lab == "mean"] < 0.05)])
        null_rate, mean_rate = np.mean(rates, 0)
        self.assertLess(abs(null_rate - 0.05), 0.03)
        self.assertLess(abs(mean_rate - 0.05), 0.03)

    def test_which_test_sees_which_change_over_seeds(self):
        for seed in range(4):
            f = tool.run_demo(seed)["fraction_called_by_gene_type"]
            self.assertGreater(f["mean_test_welch_on_counts"]["mean"], 0.95)
            self.assertLess(f["mean_test_welch_on_counts"]["disp"], 0.1)  # raw means do not move
            self.assertGreater(f["nb_dispersion_test"]["disp"], 0.85)
            self.assertLess(f["nb_dispersion_test"]["mean"], 0.07)
            self.assertLess(f["nb_dispersion_test"]["null"], 0.05)
            # log1p ties spread to mean: Brown-Forsythe on log calls more mean-only genes
            self.assertGreater(f["brown_forsythe_on_log"]["mean"], f["nb_dispersion_test"]["mean"])

    def test_bh(self):
        p = np.array([0.001, 0.008, 0.039, 0.041, 0.6])
        self.assertEqual(tool.bh(p, 0.05).tolist(), [True, True, False, False, False])


if __name__ == "__main__":
    unittest.main()
