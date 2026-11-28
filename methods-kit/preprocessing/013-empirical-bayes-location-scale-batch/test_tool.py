import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestCombat(unittest.TestCase):
    def test_plain_location_scale_equalises_batch_means_and_variances_exactly(self):
        for seed in range(3):
            Y, batch, *_ = tool.simulate(seed)
            adj, _ = tool.combat(Y, batch, empirical_bayes=False)
            means = np.array([adj[batch == b].mean(0) for b in range(3)])
            var = np.array([adj[batch == b].var(0, ddof=1) for b in range(3)])
            self.assertTrue(np.allclose(means, means[0]))
            self.assertTrue(np.allclose(var, var[0]))

    def test_inverse_gamma_method_of_moments_recovers_parameters(self):
        for seed, (a, b) in enumerate([(8.0, 7.0), (12.0, 20.0), (6.0, 2.5)]):
            d2 = 1.0 / np.random.default_rng(seed).gamma(a, 1.0 / b, 400000)
            ah, bh = tool.inverse_gamma_moments(d2)
            self.assertAlmostEqual(ah / a, 1.0, delta=0.08)
            self.assertAlmostEqual(bh / b, 1.0, delta=0.08)

    def test_posterior_is_a_fixed_point_and_shrinks_towards_prior_mean(self):
        for seed in range(3):
            Y, batch, typ, *_ = tool.simulate(seed)
            _, info = tool.combat(Y, batch, covariates=typ)
            k = 2
            pr = info["priors"][k]
            g, d = info["gamma_star"][k], info["delta_star"][k]
            n = int((batch == k).sum())
            gh = info["gamma_hat"][k]
            self.assertTrue(np.allclose(g, (n * pr["tau2"] * gh + d * pr["gamma_bar"]) / (n * pr["tau2"] + d), rtol=1e-4, atol=1e-6))
            # posterior means lie between the raw estimate and the prior mean
            self.assertTrue(np.all((g - gh) * (pr["gamma_bar"] - gh) >= -1e-9))
            self.assertLess(np.var(g), np.var(gh))

    def test_shrinkage_helps_most_in_the_small_batch(self):
        for seed in range(1, 5):
            Y, batch, typ, de, oracle, beta = tool.simulate(seed)
            sd = oracle.std(0)
            eb = tool.oracle_error(tool.combat(Y, batch, covariates=typ)[0], oracle, batch, sd)
            ls = tool.oracle_error(tool.combat(Y, batch, covariates=typ, empirical_bayes=False)[0], oracle, batch, sd)
            raw = tool.oracle_error(Y, oracle, batch, sd)
            self.assertTrue(all(e < l < r for e, l, r in zip(eb, ls, raw)))
            self.assertGreater(ls[2] - eb[2], ls[0] - eb[0])

    def test_type_in_model_protects_biology(self):
        for seed in range(1, 5):
            Y, batch, typ, de, oracle, beta = tool.simulate(seed)
            kept = tool.type_effect(tool.combat(Y, batch, covariates=typ)[0], typ, de, beta)
            lost = tool.type_effect(tool.combat(Y, batch)[0], typ, de, beta)
            self.assertAlmostEqual(kept, 1.0, delta=0.1)
            self.assertLess(lost, kept - 0.1)

    def test_equivariance_to_gene_shifts_scales_and_sample_order(self):
        Y, batch, typ, *_ = tool.simulate(3)
        adj, _ = tool.combat(Y, batch, covariates=typ)
        rng = np.random.default_rng(0)
        shift, scale = rng.normal(0, 3, Y.shape[1]), rng.uniform(0.5, 2, Y.shape[1])
        adj2, _ = tool.combat(Y * scale + shift, batch, covariates=typ)
        self.assertTrue(np.allclose(adj2, adj * scale + shift, atol=1e-6))
        perm = rng.permutation(len(Y))
        adj3, _ = tool.combat(Y[perm], batch[perm], covariates=typ[perm])
        self.assertTrue(np.allclose(adj3, adj[perm], atol=1e-8))

    def test_no_batch_effect_leaves_data_nearly_unchanged(self):
        rng = np.random.default_rng(5)
        Y = rng.normal(0, 1, (60, 300)) + rng.normal(5, 1, 300)
        batch = np.repeat([0, 1, 2], 20)
        adj, _ = tool.combat(Y, batch)
        self.assertLess(np.sqrt(np.mean((adj - Y) ** 2)), 0.15)


if __name__ == "__main__":
    unittest.main()
