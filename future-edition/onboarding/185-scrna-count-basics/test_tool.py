import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestCounts(unittest.TestCase):
    def test_nb_predicts_zeros_better_than_poisson(self):
        for s in range(5):
            r = tool.run(s)["zero_fraction_mean_abs_error"]
            self.assertLess(r["negative_binomial"], r["poisson"])
            self.assertLess(r["negative_binomial"], 0.02)

    def test_theta_recovered(self):
        for s in range(4):
            rng = np.random.default_rng(s)
            for th in (1.0, 5.0):
                X, _, _ = tool.simulate_counts(rng, theta=th)
                est = tool.fit_theta(X, tool.size_factors(X))
                self.assertLess(abs(np.log(est / th)), 0.3)

    def test_poisson_data_has_no_excess_zeros(self):
        rng = np.random.default_rng(0)
        s = rng.lognormal(0, 0.5, 3000); s /= s.mean()
        m = rng.lognormal(-0.5, 1.0, 200)
        X = rng.poisson(s[:, None] * m[None, :])
        obs = (X == 0).mean(0)
        pred = tool.predicted_zero_fraction(tool.size_factors(X), X.mean(0))
        self.assertLess(np.mean(np.abs(obs - pred)), 0.01)

    def test_detection_tracks_depth(self):
        for s in range(4):
            self.assertGreater(tool.run(s)["corr_log_library_vs_genes_detected"], 0.7)

    def test_nb_zero_formula_limits(self):
        s = np.ones(1); m = np.array([2.0])
        self.assertAlmostEqual(tool.predicted_zero_fraction(s, m, 1e9)[0], np.exp(-2), places=6)
        self.assertAlmostEqual(tool.predicted_zero_fraction(s, m, 1.0)[0], 1 / 3)


if __name__ == "__main__":
    unittest.main()
