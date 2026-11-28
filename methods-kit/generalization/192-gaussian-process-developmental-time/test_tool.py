import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestGP(unittest.TestCase):
    def test_interpolates_with_tiny_noise(self):
        t = np.linspace(0, 5, 8)
        y = np.sin(t)
        mean, var = tool.posterior(t, y, t, 1.0, 1.0, 1e-4)
        self.assertTrue(np.allclose(mean, y, atol=1e-3))
        self.assertLess(var.max(), 1e-3)

    def test_variance_returns_to_prior_far_away(self):
        t = np.array([0.0, 1.0, 2.0])
        _, var = tool.posterior(t, np.array([1.0, 0.5, 0.2]), np.array([1.0, 3.0, 100.0]), 1.0, 2.0, 0.1)
        self.assertLess(var[0], var[1])
        self.assertLess(var[1], var[2])
        self.assertAlmostEqual(var[2], 4.0, places=8)

    def test_replicates_shrink_variance(self):
        _, v1 = tool.posterior(np.array([0.0]), np.array([0.0]), np.array([0.0]), 1.0, 1.0, 0.5)
        _, v4 = tool.posterior(np.zeros(4), np.zeros(4), np.array([0.0]), 1.0, 1.0, 0.5)
        # closed form for repeated observations at one point: 1 / (1/sf^2 + n/sn^2)
        self.assertAlmostEqual(v1[0], 1 / (1 + 1 / 0.25), places=6)
        self.assertAlmostEqual(v4[0], 1 / (1 + 4 / 0.25), places=6)

    def test_coverage_with_true_hyperparameters_is_nominal(self):
        rs = [tool.experiment(s, fit=False) for s in range(600)]
        self.assertAlmostEqual(np.mean([r["cover_between_stages"] for r in rs]), 0.95, delta=0.02)
        self.assertAlmostEqual(np.mean([r["cover_extrapolation"] for r in rs]), 0.95, delta=0.03)

    def test_fitted_hyperparameters_cover_well_between_stages_but_not_beyond(self):
        rs = [tool.experiment(s, fit=True) for s in range(40)]
        between = np.mean([r["cover_between_stages"] for r in rs])
        beyond = np.mean([r["cover_extrapolation"] for r in rs])
        self.assertGreater(between, 0.85)
        self.assertLess(beyond, between - 0.1)       # extrapolation intervals are too narrow
        self.assertGreater(beyond, 0.4)

    def test_uncertainty_larger_when_extrapolating(self):
        rs = [tool.experiment(s, fit=False) for s in range(20)]
        self.assertGreater(np.mean([r["sd_extrap"] for r in rs]), 2 * np.mean([r["sd_between"] for r in rs]))

    def test_marginal_likelihood_prefers_true_scale(self):
        wins = 0
        for s in range(20):
            rng = np.random.default_rng(s)
            t = np.linspace(0, 10, 40)
            y = tool.draw_curve(rng, t, 1.5, 1.0) + rng.normal(0, 0.2, 40)
            good = tool.log_marginal_likelihood(t, y - y.mean(), 1.5, 1.0, 0.2)
            bad = tool.log_marginal_likelihood(t, y - y.mean(), 8.0, 1.0, 0.2)
            wins += good > bad
        self.assertGreaterEqual(wins, 19)

    def test_fit_recovers_scale_roughly(self):
        ells = []
        for s in range(10):
            rng = np.random.default_rng(s)
            t = np.linspace(0, 12, 60)
            y = tool.draw_curve(rng, t, 1.5, 1.0) + rng.normal(0, 0.2, 60)
            ells.append(tool.fit_hyperparameters(t, y)["ell"])
        self.assertAlmostEqual(np.median(ells), 1.5, delta=0.5)


if __name__ == "__main__":
    unittest.main()
