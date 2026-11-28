import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestPearsonResiduals(unittest.TestCase):
    def test_null_variance_is_near_one_at_every_expression_level(self):
        for seed in range(1, 5):
            X, marker, sub, depth = tool.simulate(seed)
            R = tool.pearson_residuals(X, 50.0)
            vb = tool.variance_by_expression(R, X, ~marker)
            self.assertLess(max(vb) - min(vb), 0.25)
            self.assertAlmostEqual(R.var(0)[~marker].mean(), 1.0, delta=0.12)
            self.assertAlmostEqual(R[:, ~marker].mean(), 0.0, delta=0.01)

    def test_log_normalised_variance_depends_on_expression(self):
        for seed in range(1, 5):
            X, marker, sub, depth = tool.simulate(seed)
            vb = tool.variance_by_expression(tool.log_normalise(X), X, ~marker)
            self.assertGreater(vb[0] / vb[-1], 3.0)

    def test_depth_drops_out(self):
        for seed in range(1, 5):
            X, marker, sub, depth = tool.simulate(seed)
            c_r = np.corrcoef(tool.pearson_residuals(X, 50.0)[:, ~marker].mean(1), np.log(depth))[0, 1]
            c_l = np.corrcoef(tool.log_normalise(X)[:, ~marker].mean(1), np.log(depth))[0, 1]
            self.assertLess(abs(c_r), 0.15)
            self.assertGreater(c_l, 0.5)

    def test_planted_marker_genes_have_larger_variance(self):
        for seed in range(1, 5):
            X, marker, sub, depth = tool.simulate(seed)
            v = tool.pearson_residuals(X, 50.0).var(0)
            auc = np.mean(v[marker][:, None] > v[~marker][None, :])
            self.assertGreater(auc, 0.95)
            self.assertGreater(np.median(v[marker]), np.quantile(v[~marker], 0.99))

    def test_poisson_limit_and_closed_form(self):
        X = np.array([[3.0, 1.0, 0.0], [10.0, 6.0, 4.0], [0.0, 2.0, 5.0]])
        mu = np.outer(X.sum(1), X.sum(0)) / X.sum()
        want = np.where(mu > 0, (X - mu) / np.sqrt(np.where(mu > 0, mu, 1)), 0)
        self.assertTrue(np.allclose(tool.pearson_residuals(X, np.inf, clip=None), want))
        self.assertTrue(np.allclose(tool.pearson_residuals(X, 1e12, clip=None), want, atol=1e-6))
        nb = tool.pearson_residuals(X, 2.0, clip=None)
        self.assertTrue(np.allclose(nb, (X - mu) / np.sqrt(mu + mu ** 2 / 2.0)))

    def test_clipping_and_empty_gene(self):
        X, *_ = tool.simulate(2)
        X[:, 0] = 0
        R = tool.pearson_residuals(X, 50.0, clip=3.0)
        self.assertLessEqual(np.abs(R).max(), 3.0)
        self.assertTrue(np.all(R[:, 0] == 0))
        self.assertLessEqual(np.abs(tool.pearson_residuals(X, 50.0)).max(), np.sqrt(X.shape[0]))

    def test_demo_runs(self):
        self.assertIn("marker_genes", tool.run_demo(3))


if __name__ == "__main__":
    unittest.main()
