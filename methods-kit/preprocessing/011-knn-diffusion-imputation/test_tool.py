import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _operator(seed, n=300):
    rng = np.random.default_rng(seed)
    P = np.c_[np.sort(rng.random(n)), 0.05 * rng.normal(size=n)]
    return tool.diffusion_operator(P, knn=5)


class TestDiffusionImputation(unittest.TestCase):
    def test_operator_is_stochastic_and_reversible(self):
        for seed in range(4):
            M = _operator(seed)
            self.assertTrue(np.all(M >= 0))
            self.assertTrue(np.allclose(M.sum(1), 1))
            # M = D^-1 K with symmetric K, so pi_i M_ij = pi_j M_ji with pi proportional to row sums of K
            rng = np.random.default_rng(seed)
            P = np.c_[np.sort(rng.random(300)), 0.05 * rng.normal(size=300)]
            sq = (P * P).sum(1)
            D = np.sqrt(np.maximum(sq[:, None] + sq[None, :] - 2 * P @ P.T, 0))
            sig = np.sort(D, 1)[:, 5]
            K = np.exp(-(D / sig[:, None]) ** 10.0)
            pi = ((K + K.T) / 2).sum(1)
            F = pi[:, None] * M
            self.assertTrue(np.allclose(F, F.T))

    def test_constants_preserved_and_t0_is_identity(self):
        M = _operator(1)
        X = np.random.default_rng(1).normal(size=(300, 4))
        self.assertTrue(np.array_equal(tool.diffuse(M, X, 0), X))
        self.assertTrue(np.allclose(tool.diffuse(M, np.full((300, 2), 3.5), 7), 3.5))

    def test_null_r2_formula_matches_monte_carlo(self):
        for seed in range(3):
            M = _operator(seed)
            self.assertAlmostEqual(tool.expected_null_r2(M, 0), 1 / 299, places=10)
            Z = np.random.default_rng(seed + 50).normal(size=(300, 120))
            iu = np.triu_indices(120, 1)
            for t in (1, 3):
                S = tool.diffuse(M, Z, t)
                mc = np.mean(tool.corr_columns(S, S)[iu] ** 2)
                pred = tool.expected_null_r2(M, t)
                self.assertLess(abs(mc / pred - 1), 0.15)

    def test_smoothing_raises_false_correlation_monotonically(self):
        for seed in range(3):
            M = _operator(seed)
            vals = [tool.expected_null_r2(M, t) for t in (0, 1, 3, 9)]
            self.assertTrue(all(b > a for a, b in zip(vals, vals[1:])))
            self.assertGreater(vals[2], 5 * vals[0])

    def test_imputation_recovers_signal_and_inflates_null_pairs(self):
        for seed in range(1, 4):
            rows, n = tool.analyse(seed, ts=(0, 3))
            raw, imp = rows
            self.assertGreater(imp["signal_gene_corr_with_truth"], raw["signal_gene_corr_with_truth"] + 0.05)
            self.assertGreater(imp["null_gene_pairs_mean_r2"], 5 * raw["null_gene_pairs_mean_r2"])
            self.assertAlmostEqual(imp["iid_noise_pairs_mean_r2"], imp["expected_r2_formula"],
                                   delta=0.15 * imp["expected_r2_formula"])

    def test_pca_scores_match_eigendecomposition(self):
        Y = np.random.default_rng(4).normal(size=(80, 12))
        Z = Y - Y.mean(0)
        w, V = np.linalg.eigh(Z.T @ Z)
        top = Z @ V[:, ::-1][:, :3]
        P = tool.pca(Y, 3)
        self.assertTrue(np.allclose(np.abs(P), np.abs(top)))


if __name__ == "__main__":
    unittest.main()
