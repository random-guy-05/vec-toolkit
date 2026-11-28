import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _delta_loop(X):
    """Direct per-cell loop version of the Ledoit-Wolf intensity."""
    n, p = X.shape
    Xc = X - X.mean(0)
    S = sum(np.outer(x, x) for x in Xc) / n
    mu = np.trace(S) / p
    d2 = np.linalg.norm(S - mu * np.eye(p)) ** 2 / p
    b2 = sum(np.linalg.norm(np.outer(x, x) - S) ** 2 for x in Xc) / (n ** 2 * p)
    return min(b2, d2) / d2


class TestLedoitWolf(unittest.TestCase):
    def test_delta_matches_loop_and_range(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X = rng.normal(size=(25, 12)) @ rng.normal(size=(12, 12))
            cov, delta = tool.ledoit_wolf(X)
            self.assertAlmostEqual(delta, _delta_loop(X), places=10)
            self.assertTrue(0.0 <= delta <= 1.0)
            self.assertTrue(np.allclose(cov, cov.T))
            self.assertAlmostEqual(np.trace(cov), np.trace(np.cov(X.T, bias=True)), places=8)

    def test_shrunk_covariance_invertible_when_genes_exceed_cells(self):
        rng = np.random.default_rng(0)
        X = rng.normal(size=(20, 60))
        cov, delta = tool.ledoit_wolf(X)
        self.assertGreater(np.linalg.eigvalsh(cov)[0], 1e-6)
        self.assertGreater(delta, 0.2)

    def test_delta_falls_with_sample_size(self):
        deltas = []
        for n in (40, 160, 640, 2560):
            vals = []
            for seed in range(3):
                rng = np.random.default_rng(seed)
                P, _ = tool.random_precision(rng, 30)
                vals.append(tool.ledoit_wolf(tool.sample_gaussian(rng, P, n))[1])
            deltas.append(np.mean(vals))
        self.assertTrue(np.all(np.diff(deltas) < 0))
        self.assertLess(deltas[-1], 0.1)

    def test_identity_covariance_is_fully_shrunk(self):
        # when the true covariance is already mu * I, the target is correct and delta -> 1
        vals = [tool.ledoit_wolf(np.random.default_rng(s).normal(size=(60, 40)))[1] for s in range(4)]
        self.assertGreater(min(vals), 0.8)

    def test_partial_correlation_from_known_precision(self):
        P = np.array([[2.0, -0.5, 0.0], [-0.5, 1.0, 0.3], [0.0, 0.3, 1.5]])
        R = tool.partial_correlation(P)
        self.assertAlmostEqual(R[0, 1], 0.5 / np.sqrt(2.0), places=12)
        self.assertEqual(R[0, 2], 0.0)
        # equals correlation of regression residuals on the remaining gene
        rng = np.random.default_rng(1)
        X = tool.sample_gaussian(rng, P, 200000)
        res = []
        for t in (0, 1):
            beta = np.linalg.lstsq(X[:, [2]], X[:, t], rcond=None)[0]
            res.append(X[:, t] - X[:, [2]] @ beta)
        self.assertAlmostEqual(np.corrcoef(res)[0, 1], R[0, 1], delta=0.01)

    def test_shrinkage_recovers_edges_better_than_pinv(self):
        a_lw, a_pi, e_lw, e_pi = [], [], [], []
        for seed in range(5):
            rng = np.random.default_rng(seed)
            P, truth = tool.random_precision(rng, 50)
            X = tool.sample_gaussian(rng, P, 40)
            lw, _ = tool.pcor_ledoit_wolf(X)
            pi = tool.pcor_pinv(X)
            a_lw.append(tool.edge_auc(lw, truth))
            a_pi.append(tool.edge_auc(pi, truth))
            iu = np.triu_indices(50, 1)
            tp = tool.partial_correlation(P)
            e_lw.append(np.sqrt(np.mean((lw[iu] - tp[iu]) ** 2)))
            e_pi.append(np.sqrt(np.mean((pi[iu] - tp[iu]) ** 2)))
        self.assertGreater(np.mean(a_lw), np.mean(a_pi) + 0.1)
        self.assertGreater(np.mean(a_lw), 0.7)
        self.assertLess(np.mean(e_lw), np.mean(e_pi))

    def test_large_sample_matches_plain_inverse(self):
        rng = np.random.default_rng(3)
        P, truth = tool.random_precision(rng, 20)
        X = tool.sample_gaussian(rng, P, 20000)
        lw, delta = tool.pcor_ledoit_wolf(X)
        S = np.cov(X.T, bias=True)
        plain = tool.partial_correlation(np.linalg.inv(S))
        self.assertLess(np.abs(lw - plain).max(), 0.03)
        self.assertGreater(tool.edge_auc(lw, truth), 0.98)


if __name__ == "__main__":
    unittest.main()
