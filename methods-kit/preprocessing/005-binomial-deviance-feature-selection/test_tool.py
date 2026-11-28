import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

def _brute(X):
    n = X.sum(1)
    pi = X.sum(0) / X.sum()
    D = np.zeros(X.shape[1])
    for g in range(X.shape[1]):
        for c in range(X.shape[0]):
            x, m = X[c, g], n[c] * pi[g]
            if x > 0:
                D[g] += 2 * x * np.log(x / m)
            if n[c] - x > 0:
                D[g] += 2 * (n[c] - x) * np.log((n[c] - x) / (n[c] - m))
    return D


class TestBinomialDeviance(unittest.TestCase):
    def test_matches_brute_force_loop(self):
        for seed in range(3):
            X, *_ = tool.simulate(seed, n_cells=40, n_genes=30, n_var=5)
            X[:, 0] = 0                          # an all-zero gene
            self.assertTrue(np.allclose(tool.binomial_deviance(X), _brute(X)))
            self.assertEqual(tool.binomial_deviance(X)[0], 0.0)

    def test_zero_for_exactly_constant_proportions(self):
        n = np.array([100.0, 500.0, 2500.0, 40.0])
        pi = np.array([0.5, 0.3, 0.15, 0.05])
        self.assertTrue(np.allclose(tool.binomial_deviance(np.outer(n, pi)), 0.0, atol=1e-9))

    def test_squared_residuals_sum_to_deviance_and_signs(self):
        X, *_ = tool.simulate(2, n_cells=60, n_genes=40, n_var=5)
        R = tool.deviance_residuals(X)
        self.assertTrue(np.allclose((R ** 2).sum(0), tool.binomial_deviance(X)))
        n = X.sum(1, keepdims=True)
        mu = n * X.sum(0, keepdims=True) / X.sum()
        self.assertTrue(np.all(np.sign(R[X != mu]) == np.sign((X - mu)[X != mu])))

    def test_null_deviance_is_about_n_cells_minus_one(self):
        for seed in range(1, 5):
            Xn, _, _ = tool.simulate(seed + 100, structure=False)
            D = tool.binomial_deviance(Xn)
            sel = Xn.mean(0) >= 10
            self.assertGreater(sel.sum(), 50)
            self.assertAlmostEqual(D[sel].mean() / (Xn.shape[0] - 1), 1.0, delta=0.05)

    def test_planted_genes_ranked_high_and_beat_log_variance(self):
        for seed in range(1, 5):
            X, var, depth = tool.simulate(seed)
            a = tool.auc(tool.binomial_deviance(X), var)
            self.assertGreater(a, 0.88)
            self.assertGreater(a, tool.auc(tool.log_variance(X), var) + 0.15)

    def test_deviance_grows_with_planted_fold(self):
        means = []
        for fold in (1.0, 1.6, 2.5, 4.0):
            X, var, _ = tool.simulate(5, fold=fold)
            means.append(tool.binomial_deviance(X)[var].mean())
        self.assertTrue(np.all(np.diff(means) > 0))

    def test_invariant_to_cell_order_and_gene_order(self):
        X, *_ = tool.simulate(3, n_cells=100, n_genes=50, n_var=5)
        rng = np.random.default_rng(0)
        pc, pg = rng.permutation(100), rng.permutation(50)
        D = tool.binomial_deviance(X)
        self.assertTrue(np.allclose(tool.binomial_deviance(X[pc][:, pg]), D[pg]))

    def test_demo_runs(self):
        self.assertIn("auc_planted", tool.run_demo(2))


if __name__ == "__main__":
    unittest.main()
