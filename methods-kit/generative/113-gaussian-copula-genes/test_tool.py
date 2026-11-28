import importlib.util
import math
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("generative_tool_%s" % os.path.basename(_HERE).split("-")[0],
                                               os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestGaussianCopula(unittest.TestCase):
    def test_norm_ppf_inverts_norm_cdf(self):
        u = np.r_[1e-10, 1e-6, 0.001, 0.02425, 0.1, 0.5, 0.77, 0.99, 1 - 1e-7]
        np.testing.assert_allclose(tool.norm_cdf(tool.norm_ppf(u)), u, rtol=1e-9)
        x = np.linspace(-6, 6, 49)
        np.testing.assert_allclose(tool.norm_ppf(tool.norm_cdf(x)), x, atol=1e-7)
        self.assertAlmostEqual(float(tool.norm_ppf(np.array([0.975]))[0]), 1.959963984540054, places=9)

    def test_nb_cdf_matches_lgamma_pmf(self):
        for mu, size in [(0.5, 0.7), (4.0, 2.0), (25.0, 10.0)]:
            F = tool.nb_cdf_table(mu, size, 60)
            p = mu / (mu + size)
            pmf = [math.exp(math.lgamma(k + size) - math.lgamma(size) - math.lgamma(k + 1)
                            + size * math.log(1 - p) + k * math.log(p)) for k in range(61)]
            np.testing.assert_allclose(F, np.cumsum(pmf), rtol=1e-10, atol=1e-14)

    def test_normal_scores_are_standard_normal(self):
        # randomised PIT of counts from the fitted NB gives N(0, 1) scores, even for low-count genes
        for seed in range(3):
            rng = np.random.default_rng(seed)
            mu, size = np.array([0.3, 2.0, 15.0]), np.array([0.8, 3.0, 5.0])
            Y = tool.simulate(20000, mu, size, np.eye(3), rng)
            Z = tool.counts_to_normal_scores(Y, mu, size, rng)
            np.testing.assert_allclose(Z.mean(0), 0.0, atol=0.03)
            np.testing.assert_allclose(Z.std(0), 1.0, atol=0.03)

    def test_planted_correlation_recovered(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            G = 6
            R = np.full((G, G), -0.2)               # two modules, negatively related to each other
            R[:3, :3], R[3:, 3:] = 0.6, 0.4
            np.fill_diagonal(R, 1.0)
            mu = np.full(G, 12.0)
            Y = tool.simulate(6000, mu, np.full(G, 4.0), R, rng)
            _, _, R_hat = tool.fit_copula(Y, rng)
            self.assertLess(np.abs(R_hat - R).max(), 0.06)

    def test_identity_copula_gives_no_correlation(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            Y = tool.simulate(5000, np.linspace(1, 20, 8), np.full(8, 2.0), np.eye(8), rng)
            C = np.corrcoef(Y.T)
            self.assertLess(np.abs(C[~np.eye(8, dtype=bool)]).max(), 0.06)

    def test_simulated_marginals_match_fit(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            Y, _, _, _ = tool.planted_population(rng, n=3000, genes=8, module=4)
            mu, size, R_hat = tool.fit_copula(Y, rng)
            S = tool.simulate(40000, mu, size, R_hat, rng)
            np.testing.assert_allclose(S.mean(0), mu, rtol=0.03)
            np.testing.assert_allclose(S.var(0), mu + mu ** 2 / size, rtol=0.08)

    def test_copula_keeps_module_and_independent_loses_it(self):
        for seed in range(3):
            d = tool.run_demo(seed)
            self.assertGreater(d["copula_simulation"]["mean_count_corr_within_module"], 0.5)
            self.assertLess(abs(d["independent_simulation"]["mean_count_corr_within_module"]), 0.05)

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(1), tool.run_demo(1))


if __name__ == "__main__":
    unittest.main()
