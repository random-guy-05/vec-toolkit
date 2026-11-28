import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestProportionality(unittest.TestCase):
    def test_scale_invariance_exact(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X = rng.lognormal(3, 1, (80, 12))
            s = np.exp(rng.normal(0, 2, (80, 1)))
            a = tool.rho_p(X, pseudo=0.0)
            b = tool.rho_p(X * s, pseudo=0.0)
            self.assertLess(np.abs(a - b).max(), 1e-10)

    def test_constant_ratio_gives_one_and_range(self):
        rng = np.random.default_rng(0)
        X = rng.lognormal(3, 1, (100, 6))
        X[:, 1] = 3.7 * X[:, 0]
        R = tool.rho_p(X, pseudo=0.0)
        self.assertAlmostEqual(R[0, 1], 1.0, places=10)
        self.assertTrue(np.allclose(R, R.T))
        self.assertLessEqual(R.max(), 1.0 + 1e-12)
        self.assertGreaterEqual(R.min(), -1.0 - 1e-12)

    def test_matches_variance_form(self):
        rng = np.random.default_rng(1)
        Z = tool.clr(rng.lognormal(3, 1, (60, 5)), 0.0)
        R = tool.rho_p(rng.lognormal(3, 1, (60, 5)) * 0 + np.exp(Z), 0.0)
        for i in range(5):
            for j in range(5):
                if i != j:
                    ref = 1 - np.var(Z[:, i] - Z[:, j], ddof=1) / (np.var(Z[:, i], ddof=1) + np.var(Z[:, j], ddof=1))
                    self.assertAlmostEqual(R[i, j], ref, places=10)

    def test_rho_p_separates_better_under_depth_variation(self):
        f_rho, f_cor, a_rho, a_cor = [], [], [], []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            X, truth = tool.simulate_counts(rng)
            R, C = tool.rho_p(X), np.corrcoef(X.T)
            a_rho.append(tool.pair_auc(R, truth))
            a_cor.append(tool.pair_auc(C, truth))
            f_rho.append(tool.fpr_at_recall(R, truth))
            f_cor.append(tool.fpr_at_recall(C, truth))
        self.assertGreater(min(a_rho), 0.99)
        self.assertGreater(np.mean(a_rho), np.mean(a_cor) + 0.05)
        self.assertLess(max(f_rho), 0.03)
        self.assertGreater(np.mean(f_cor), 0.15)

    def test_closure_creates_spurious_negative_correlation(self):
        for seed in range(4):
            c_abs, c_sh, rp, rp_abs = tool.closure_artifact(np.random.default_rng(seed))
            self.assertLess(abs(c_abs), 0.15)
            self.assertLess(c_sh, -0.4)
            # clr of shares equals clr of abundance, so the answer does not move
            self.assertAlmostEqual(rp, rp_abs, places=8)

    def test_auc_helper(self):
        self.assertEqual(tool.auc([3, 4], [1, 2]), 1.0)
        self.assertEqual(tool.auc([1, 1], [1, 1]), 0.5)


if __name__ == "__main__":
    unittest.main()
