import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestFastICA(unittest.TestCase):
    def test_whitening_gives_identity_covariance(self):
        for seed in range(3):
            X, _, _, _ = tool.make_programmes(np.random.default_rng(seed), n_genes=500)
            Z, K = tool.whiten(X, 4)
            self.assertTrue(np.allclose(Z.T @ Z / len(Z), np.eye(4), atol=1e-10))
            self.assertTrue(np.allclose((X - X.mean(0)) @ K, Z))

    def test_unmixing_matrix_is_orthogonal(self):
        X, _, _, _ = tool.make_programmes(np.random.default_rng(1), n_genes=800)
        Z, _ = tool.whiten(X, 4)
        W, _ = tool.fastica(Z, seed=0)
        self.assertTrue(np.allclose(W @ W.T, np.eye(4), atol=1e-8))

    def test_noiseless_two_source_mixture_is_unmixed_exactly(self):
        # closed form: with two independent sources and no noise, the unmixed outputs equal the sources
        for seed in range(3):
            rng = np.random.default_rng(seed)
            S = np.column_stack([rng.laplace(size=5000), rng.uniform(-1, 1, 5000)])
            S = (S - S.mean(0)) / S.std(0)
            M = rng.standard_normal((2, 2))
            Z, _ = tool.whiten(S @ M, 2)
            W, _ = tool.fastica(Z, seed=seed)
            self.assertGreater(tool.matched_corr(Z @ W.T, S).min(), 0.999)

    def test_planted_programmes_recovered_better_than_pca(self):
        for seed in range(4):
            X, S, A, on = tool.make_programmes(np.random.default_rng(seed))
            S_ica, A_ica = tool.ica_programmes(X, 4, seed=seed)
            S_pca = tool.pca_programmes(X, 4)
            self.assertGreater(tool.matched_corr(S_ica, S).min(), 0.98)
            self.assertLess(tool.amari_index(tool.abs_corr(S_ica, S)), 0.05)
            self.assertGreater(tool.amari_index(tool.abs_corr(S_pca, S)), 0.15)
            self.assertGreater(tool.matched_corr(A_ica.T, A.T).min(), 0.98)
            self.assertGreater(min(tool.top_gene_precision(S_ica, on, S)), 0.75)

    def test_orientation_puts_heavy_tail_up(self):
        X, S, _, _ = tool.make_programmes(np.random.default_rng(5))
        S_ica, _ = tool.ica_programmes(X, 4)
        self.assertTrue(np.all(np.sum(S_ica ** 3, axis=0) > 0))

    def test_equivariant_to_invertible_mixing_of_cells(self):
        # whitening absorbs any invertible linear map of the cell columns: the programmes do not change
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, S, _, _ = tool.make_programmes(rng, n_genes=1500, n_cells=8, noise=0.0)
            B = rng.standard_normal((8, 8)) + 3 * np.eye(8)
            S1, _ = tool.ica_programmes(X, 4, seed=0)
            S2, _ = tool.ica_programmes(X @ B, 4, seed=1)
            self.assertGreater(tool.matched_corr(S1, S2).min(), 0.999)

    def test_gaussian_programmes_are_not_identifiable(self):
        bad = []
        for seed in range(3):
            X, S, _, _ = tool.make_programmes(np.random.default_rng(seed), gaussian=True)
            S_ica, _ = tool.ica_programmes(X, 4, seed=seed)
            bad.append(tool.amari_index(tool.abs_corr(S_ica, S)))
        self.assertGreater(np.mean(bad), 0.1)

    def test_amari_index_closed_forms(self):
        P = np.eye(4)[[2, 0, 3, 1]] * np.array([3.0, 0.5, 2.0, 1.0])
        self.assertAlmostEqual(tool.amari_index(P), 0.0)
        self.assertAlmostEqual(tool.amari_index(np.ones((4, 4))), 1.0)


if __name__ == "__main__":
    unittest.main()
