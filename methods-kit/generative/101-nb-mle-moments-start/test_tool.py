import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("generative_tool_%s" % os.path.basename(_HERE).split("-")[0],
                                               os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def max_rel_grad_err(loss_fn, params, grads, n_check=40, eps=1e-5, seed=0):
    """Compare analytic grads with central differences on a random subset of parameter entries."""
    rng = np.random.default_rng(seed)
    worst = 0.0
    for _ in range(n_check):
        k = int(rng.integers(len(params)))
        idx = tuple(int(rng.integers(d)) for d in params[k].shape)
        old = params[k][idx]
        params[k][idx] = old + eps
        up = loss_fn(params)
        params[k][idx] = old - eps
        dn = loss_fn(params)
        params[k][idx] = old
        num = (up - dn) / (2 * eps)
        ana = grads[k][idx]
        worst = max(worst, abs(num - ana) / max(1e-7, abs(num) + abs(ana)))
    return worst
import math


class TestNBMLE(unittest.TestCase):
    def test_special_functions(self):
        g = 0.5772156649015329
        self.assertAlmostEqual(float(tool.digamma(1.0)), -g, places=9)
        self.assertAlmostEqual(float(tool.digamma(0.5)), -g - 2 * math.log(2), places=9)
        self.assertAlmostEqual(float(tool.trigamma(1.0)), math.pi ** 2 / 6, places=9)
        x = np.array([0.3, 2.5, 40.0])
        e = 1e-6
        self.assertTrue(np.allclose((tool.digamma(x + e) - tool.digamma(x - e)) / (2 * e), tool.trigamma(x), rtol=1e-6))

    def test_theta_score_matches_finite_difference(self):
        rng = np.random.default_rng(0)
        x = rng.poisson(3, 60).astype(float)
        mu = np.full(60, 2.7)
        for th in (0.4, 3.0, 25.0):
            e = 1e-5
            f = lambda t: tool.nb_logpmf(x, mu, t).sum()
            g, h = tool.nb_theta_score(x, mu, th)
            self.assertAlmostEqual(g, (f(th + e) - f(th - e)) / (2 * e), delta=1e-4 * (1 + abs(g)))
            g2, _ = tool.nb_theta_score(x, mu, th + e)
            g1, _ = tool.nb_theta_score(x, mu, th - e)
            self.assertAlmostEqual(h, (g2 - g1) / (2 * e), delta=1e-3 * (1 + abs(h)))

    def test_pmf_sums_to_one(self):
        k = np.arange(0, 400)
        self.assertAlmostEqual(float(np.exp(tool.nb_logpmf(k, 4.0, 1.5)).sum()), 1.0, places=8)

    def test_mle_is_a_maximum(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            s = np.exp(rng.normal(0, 0.4, 300))
            x = tool.simulate_gene(rng, 300, 1.5, 2.0, s)
            fit = tool.nb_fit(x, s)
            for dm, dt in [(1.05, 1), (0.95, 1), (1, 1.1), (1, 0.9), (1.03, 0.95)]:
                ll = tool.nb_logpmf(x, s * fit["m"] * dm, fit["theta"] * dt).sum()
                self.assertGreaterEqual(fit["loglik"], ll - 1e-7)

    def test_recovers_planted_parameters_and_beats_moments(self):
        errs = []
        for seed in range(6):
            rng = np.random.default_rng(100 + seed)
            s = np.exp(rng.normal(0, 0.3, 800))
            x = tool.simulate_gene(rng, 800, 0.8, 1.0, s)
            fit = tool.nb_fit(x, s)
            mom = tool.nb_moments_start(x, s)
            ll_mom = tool.nb_logpmf(x, s * mom[0], mom[1]).sum()
            self.assertGreaterEqual(fit["loglik"], ll_mom - 1e-9)
            errs.append(abs(math.log(fit["theta"])))
            self.assertLess(abs(math.log(fit["m"] / 0.8)), 0.15)
        self.assertLess(np.median(errs), 0.2)

    def test_poisson_data_is_not_called_overdispersed(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            x = rng.poisson(5.0, 2000).astype(float)
            fit = tool.nb_fit(x)
            ll_pois = np.sum(-x.mean() + x * np.log(x.mean()) - tool._lgamma(x + 1.0))
            self.assertGreater(fit["theta"], 30)
            self.assertLess(fit["loglik"] - ll_pois, 4.0)       # no real gain over Poisson
            self.assertAlmostEqual(fit["m"], x.mean(), places=3)

    def test_mle_beats_naive_moments_on_overdispersed_genes(self):
        mle, naive = [], []
        for seed in range(10):
            rng = np.random.default_rng(200 + seed)
            s = np.exp(rng.normal(0, 0.5, 400))
            x = tool.simulate_gene(rng, 400, 4.0, 1.0, s)
            mle.append(abs(math.log(tool.nb_fit(x, s)["theta"])))
            naive.append(abs(math.log(tool.naive_theta(x))))
        self.assertLess(np.median(mle), np.median(naive))

    def test_weights_equal_duplication(self):
        rng = np.random.default_rng(5)
        x = tool.simulate_gene(rng, 200, 2.0, 3.0, np.ones(200))
        w = rng.integers(1, 4, 200).astype(float)
        a = tool.nb_fit(x, w=w)
        b = tool.nb_fit(np.repeat(x, w.astype(int)))
        self.assertAlmostEqual(a["theta"] / b["theta"], 1.0, places=3)
        self.assertAlmostEqual(a["m"] / b["m"], 1.0, places=4)

    def test_cli_deterministic(self):
        self.assertEqual(tool.run_demo(1), tool.run_demo(1))


if __name__ == "__main__":
    unittest.main()
