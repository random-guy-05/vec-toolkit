import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)


class TestNBSampler(unittest.TestCase):
    def test_mom_recovers_known_theta(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            mu = np.array([0.5, 2.0, 5.0, 10.0])
            theta = np.array([1.0, 2.0, 4.0, 3.0])
            Y = tool.sample_nb(np.tile(mu, (40000, 1)), np.tile(theta, (40000, 1)), rng)
            m, th = tool.fit_theta_mom(Y)
            np.testing.assert_allclose(m, mu, rtol=0.03)
            np.testing.assert_allclose(th, theta, rtol=0.15)

    def test_mom_on_poisson_returns_large_theta(self):
        rng = np.random.default_rng(0)
        Y = rng.poisson(3.0, size=(20000, 5))
        self.assertGreater(np.median(tool.fit_theta_mom(Y)[1]), 50)

    def test_nb_zero_fraction_closed_form(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            for mu, th in ((0.7, 0.8), (3.0, 2.5), (8.0, 5.0)):
                y = tool.sample_nb(np.full(100000, mu), np.full(100000, th), rng)
                self.assertAlmostEqual((y == 0).mean(), tool.nb_zero_fraction(mu, th), delta=0.006)
        # NB zero fraction always exceeds Poisson at equal mean, and -> Poisson as theta -> inf
        for mu in (0.3, 1.0, 4.0):
            self.assertGreater(tool.nb_zero_fraction(mu, 2.0), tool.poisson_zero_fraction(mu))
            self.assertAlmostEqual(tool.nb_zero_fraction(mu, 1e7), tool.poisson_zero_fraction(mu), places=5)

    def test_poisson_underestimates_zeros_and_variance(self):
        for s in SEEDS:
            g = tool.run(s)["generators"]
            self.assertLess(g["poisson"]["zero_fraction_mean_signed_err"], -0.015)
            self.assertLess(g["nb_mom"]["zero_fraction_mean_abs_err"], g["poisson"]["zero_fraction_mean_abs_err"])
            self.assertLess(g["poisson"]["log_variance_ratio_median"], -0.2)
            self.assertLess(abs(g["nb_mom"]["log_variance_ratio_median"]), 0.1)
            self.assertLess(abs(g["nb_mom"]["total_zero_fraction"] - g["truth"]["total_zero_fraction"]), 0.02)

    def test_fitted_theta_tracks_lognormal_theory(self):
        for s in SEEDS:
            r = tool.run(s)
            self.assertGreater(r["theta_log_corr"], 0.6)
            self.assertLess(abs(np.log(r["theta_hat_median"] / r["theta_true_median"])), 0.3)

    def test_zero_ratio_grows_with_mean(self):
        rows = tool.run(7)["closed_form_zero_fraction_at_theta_true_median"]
        ratio = [r["nb"] / r["poisson"] for r in rows]
        self.assertTrue(all(b > a for a, b in zip(ratio, ratio[1:])))

    def test_deterministic(self):
        self.assertEqual(tool.run(4), tool.run(4))


if __name__ == "__main__":
    unittest.main()
