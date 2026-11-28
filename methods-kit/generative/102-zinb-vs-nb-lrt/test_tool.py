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


class TestZINBLRT(unittest.TestCase):
    def test_zinb_pmf_sums_to_one(self):
        k = np.arange(0, 300).astype(float)
        p = np.exp(tool.zinb_loglik(k, np.full(300, 3.0), 1.2, 0.25))
        self.assertAlmostEqual(float(p.sum()), 1.0, places=7)

    def test_em_recovers_planted_inflation(self):
        est = []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            s = np.exp(rng.normal(0, 0.2, 1500))
            x = tool.simulate_zinb(rng, 1500, 5.0, 4.0, 0.3, s)
            fit = tool.zinb_fit(x, s)
            est.append(fit["pi"])
            self.assertLess(abs(fit["m"] / 5.0 - 1), 0.15)
        self.assertLess(abs(np.mean(est) - 0.3), 0.05)

    def test_em_loglik_at_least_nb_and_is_a_maximum(self):
        rng = np.random.default_rng(1)
        x = tool.simulate_zinb(rng, 400, 3.0, 2.0, 0.2, np.ones(400))
        z = tool.zinb_fit(x)
        nb = tool.nb_fit(x)
        self.assertGreaterEqual(z["loglik"], nb["loglik"] - 1e-6)
        for dm, dt, dp in [(1.05, 1, 1), (1, 1.1, 1), (1, 1, 1.15), (1, 1, 0.85)]:
            ll = tool.zinb_loglik(x, np.full(400, z["m"] * dm), z["theta"] * dt, z["pi"] * dp).sum()
            self.assertGreaterEqual(z["loglik"], ll - 1e-3)

    def test_low_mean_overdispersed_gene_is_not_flagged(self):
        # many zeros, but all explained by the NB: the test should not reject more than chance
        ps = []
        for seed in range(30):
            rng = np.random.default_rng(1000 + seed)
            x = tool.simulate_zinb(rng, 300, 0.5, 0.3, 0.0, np.ones(300))
            ps.append(tool.lrt_zinb_vs_nb(x)["p"])
        self.assertGreater((np.array(ps) > 0.5).mean(), 0.4)
        self.assertLess((np.array(ps) < 0.05).mean(), 0.15)

    def test_power_against_planted_inflation(self):
        ps = []
        for seed in range(12):
            rng = np.random.default_rng(2000 + seed)
            x = tool.simulate_zinb(rng, 400, 4.0, 3.0, 0.25, np.ones(400))
            ps.append(tool.lrt_zinb_vs_nb(x)["p"])
        self.assertGreater((np.array(ps) < 0.01).mean(), 0.9)

    def test_boundary_p_value_formula(self):
        # P(chi2_1 > 3.841) = 0.05, so the boundary p-value is 0.025
        self.assertAlmostEqual(0.5 * math.erfc(math.sqrt(3.841 / 2)), 0.025, places=3)

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(2), tool.run_demo(2))


if __name__ == "__main__":
    unittest.main()
