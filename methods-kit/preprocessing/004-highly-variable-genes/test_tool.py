import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

def _fin(s):
    return np.where(np.isfinite(s), s, -1e9)


class TestHVG(unittest.TestCase):
    def test_planted_genes_are_recovered(self):
        for seed in range(1, 5):
            X, var = tool.simulate(seed)
            a_naive = tool.auc(_fin(tool.naive_dispersion(X)), var)
            a_bin = tool.auc(_fin(tool.binned_dispersion(X)), var)
            a_res = tool.auc(_fin(tool.residual_variance(X, 50.0)), var)
            self.assertGreater(a_naive, 0.88)
            self.assertGreater(a_bin, a_naive)
            self.assertGreater(a_res, a_naive)
            self.assertGreater(tool.top_k_precision(tool.residual_variance(X, 50.0), var, int(var.sum())), 0.7)

    def test_mean_dependence_on_data_without_structure(self):
        for seed in range(1, 5):
            Xn, _ = tool.simulate(seed + 50, structure=False)
            m = Xn.mean(0)
            self.assertGreater(tool.spearman(tool.naive_dispersion(Xn), m), 0.3)
            self.assertLess(abs(tool.spearman(tool.binned_dispersion(Xn), m)), 0.1)
            self.assertLess(abs(tool.spearman(tool.residual_variance(Xn, 50.0), m)), 0.1)

    def test_wrong_dispersion_leaves_a_mean_trend(self):
        Xn, _ = tool.simulate(60, structure=False)
        m = Xn.mean(0)
        self.assertGreater(tool.spearman(tool.residual_variance(Xn, 100.0), m), 0.25)

    def test_poisson_data_has_variance_over_mean_one(self):
        rng = np.random.default_rng(0)
        X = rng.poisson(rng.uniform(2, 50, 200)[None, :] * np.ones((4000, 1))).astype(float)
        self.assertAlmostEqual(float(np.median(tool.naive_dispersion(X))), 1.0, delta=0.05)

    def test_gene_order_equivariance(self):
        X, var = tool.simulate(3, n_cells=300, n_genes=400, n_var=30)
        perm = np.random.default_rng(1).permutation(X.shape[1])
        for f in (tool.naive_dispersion, tool.binned_dispersion, lambda Z: tool.residual_variance(Z, 50.0)):
            a, b = f(X), f(X[:, perm])
            self.assertTrue(np.allclose(a[perm], b, equal_nan=True))

    def test_auc_helper(self):
        self.assertEqual(tool.auc(np.array([3.0, 2.0, 1.0, 0.0]), np.array([True, True, False, False])), 1.0)
        self.assertEqual(tool.auc(np.zeros(4), np.array([True, False, True, False])), 0.5)


if __name__ == "__main__":
    unittest.main()
