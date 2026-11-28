import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _problem(seed, p=14, n=80):
    rng = np.random.default_rng(seed)
    P, truth = tool.random_precision(rng, p, density=0.1)
    return np.corrcoef(tool.sample(rng, P, n).T), truth


class TestGraphicalLasso(unittest.TestCase):
    def test_lasso_orthogonal_design_is_soft_threshold(self):
        s = np.array([0.9, -0.2, 0.05, -1.4])
        b = tool.lasso_cov(np.eye(4), s, 0.3, np.zeros(4))
        self.assertTrue(np.allclose(b, [0.6, 0.0, 0.0, -1.1]))

    def test_kkt_conditions_hold(self):
        for seed in range(4):
            S, _ = _problem(seed)
            for lam in (0.05, 0.15, 0.4):
                Th, W, _ = tool.graphical_lasso(S, lam)
                self.assertLess(tool.kkt_violation(S, Th, W, lam), 1e-6)
                self.assertGreater(np.linalg.eigvalsh(Th)[0], 0)
                self.assertTrue(np.allclose(Th, Th.T))

    def test_zero_penalty_is_plain_inverse(self):
        for seed in range(3):
            S, _ = _problem(seed)
            Th, _, _ = tool.graphical_lasso(S, 1e-9)
            self.assertLess(np.abs(Th - np.linalg.inv(S)).max(), 1e-5)

    def test_solution_beats_perturbations(self):
        S, _ = _problem(0)
        lam = 0.15
        Th, _, _ = tool.graphical_lasso(S, lam)
        f0 = tool.objective(S, Th, lam)
        rng = np.random.default_rng(0)
        for _ in range(30):
            E = rng.normal(size=Th.shape)
            E = (E + E.T) * 0.01
            self.assertGreater(tool.objective(S, Th + E, lam), f0 - 1e-10)

    def test_sparsity_is_monotone_in_lambda(self):
        S, _ = _problem(1)
        counts = [int((np.abs(tool.graphical_lasso(S, lam)[0]) > 1e-8).sum()) for lam in (0.05, 0.1, 0.2, 0.4, 0.8)]
        self.assertTrue(all(a >= b for a, b in zip(counts, counts[1:])))
        self.assertEqual(counts[-1], S.shape[0])        # only the diagonal remains

    def test_large_lambda_gives_diagonal(self):
        S, _ = _problem(2)
        Th, _, _ = tool.graphical_lasso(S, 1.0)
        self.assertTrue(np.allclose(Th, np.diag(1.0 / (np.diag(S) + 1.0))))

    def test_path_recovers_planted_network(self):
        a, b = [], []
        for seed in range(4):
            S, truth = _problem(seed, p=16, n=60)
            a.append(tool.edge_auc(tool.path_edge_scores(S, [0.05, 0.1, 0.2, 0.3, 0.45]), truth))
            b.append(tool.edge_auc(np.abs(np.linalg.inv(S)), truth))
        self.assertGreater(np.mean(a), 0.9)
        self.assertGreaterEqual(np.mean(a), np.mean(b) - 0.01)


if __name__ == "__main__":
    unittest.main()
