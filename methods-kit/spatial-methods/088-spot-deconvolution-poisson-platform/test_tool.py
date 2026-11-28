import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("spatial_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestPoissonDeconv(unittest.TestCase):
    def test_loglik_never_decreases_and_pi_on_simplex(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            Mu = tool.make_reference(120, 5, rng)
            Y, P, _ = tool.simulate(Mu, 150, 800, rng)
            f = tool.fit(Y, Mu)
            self.assertTrue(np.all(np.diff(f["loglik_trace"]) > -1e-6))
            self.assertTrue(np.allclose(f["pi"].sum(1), 1) and np.all(f["pi"] >= 0))
            self.assertAlmostEqual(float(np.mean(np.log(f["gamma"]))), 0.0, places=10)

    def test_noise_free_recovery_of_pi_and_gamma(self):
        rng = np.random.default_rng(0)
        Mu = tool.make_reference(80, 4, rng)
        n_g = 80
        gamma = np.exp(rng.normal(0, 0.6, n_g))
        gamma /= np.exp(np.mean(np.log(gamma)))
        pi = rng.dirichlet(np.ones(4), 120)
        Y = 1000.0 * (pi @ Mu.T) * gamma[None, :]            # expected counts, no sampling noise
        f = tool.fit(Y, Mu, n_outer=800, ridge=0.0)
        self.assertLess(np.abs(f["pi"] - pi).max(), 0.01)
        self.assertLess(np.abs(np.log(f["gamma"]) - np.log(gamma)).max(), 0.02)

    def test_fixed_point_condition_of_the_mixture(self):
        rng = np.random.default_rng(1)
        Mu = tool.make_reference(100, 5, rng)
        Y, _, _ = tool.simulate(Mu, 60, 3000, rng)
        f = tool.fit(Y, Mu, n_outer=600)
        g = f["gamma"]
        c = g @ Mu
        nu = g[:, None] * Mu / c[None, :]
        w = f["pi"] * c
        w /= w.sum(1, keepdims=True)
        score = ((Y / (w @ nu.T)) @ nu) / Y.sum(1)[:, None]      # derivative of the multinomial log-lik wrt w_t, over total
        self.assertTrue(np.all(score < 1 + 0.02))
        self.assertTrue(np.all(np.abs(score[w > 1e-3] - 1) < 0.02))

    def test_modelling_gamma_beats_ignoring_it(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            Mu = tool.make_reference(250, 6, rng)
            Y, P, g_true = tool.simulate(Mu, 400, 1500, rng, platform_sd=0.8)
            e0 = tool.rmse(tool.fit(Y, Mu, estimate_gamma=False)["pi"], P)
            f = tool.fit(Y, Mu)
            e1 = tool.rmse(f["pi"], P)
            eo = tool.rmse(tool.fit(Y, Mu, estimate_gamma=False, gamma=g_true)["pi"], P)
            self.assertLess(e1, 0.7 * e0)
            self.assertLess(e1, 1.35 * eo)
            self.assertGreater(np.corrcoef(np.log(f["gamma"]), np.log(g_true))[0, 1], 0.9)

    def test_no_platform_effect_costs_little(self):
        rng = np.random.default_rng(5)
        Mu = tool.make_reference(250, 6, rng)
        Y, P, _ = tool.simulate(Mu, 400, 1500, rng, platform_sd=0.0)
        e0 = tool.rmse(tool.fit(Y, Mu, estimate_gamma=False)["pi"], P)
        e1 = tool.rmse(tool.fit(Y, Mu)["pi"], P)
        self.assertLess(e1, 1.3 * e0)

    def test_benefit_of_modelling_gamma_shrinks_when_all_spots_share_one_mixture(self):
        rng = np.random.default_rng(6)
        Mu = tool.make_reference(250, 6, rng)
        ratio = []
        for conc in (0.4, 500.0):
            Y, P, _ = tool.simulate(Mu, 400, 1500, rng, platform_sd=0.7, concentration=conc)
            e1 = tool.rmse(tool.fit(Y, Mu)["pi"], P)
            e0 = tool.rmse(tool.fit(Y, Mu, estimate_gamma=False)["pi"], P)
            ratio.append(e1 / e0)
        self.assertGreater(ratio[1], ratio[0] + 0.15)


if __name__ == "__main__":
    unittest.main()
