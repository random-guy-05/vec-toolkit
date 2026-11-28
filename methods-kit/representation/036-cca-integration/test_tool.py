import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestClassicalCCA(unittest.TestCase):
    def test_matches_generalised_eigen_reference(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X, Y, _, _ = tool.make_paired_views(rng, n=400, p=6, q=5)
            _, _, rho = tool.cca(X, Y, 5)
            self.assertTrue(np.allclose(rho, tool.cca_eig_reference(X, Y)[:5], atol=1e-8))

    def test_variates_are_whitened_and_paired(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, Y, _, _ = tool.make_paired_views(rng, n=500)
            A, B, rho = tool.cca(X, Y, 4)
            U = (X - X.mean(0)) @ A
            V = (Y - Y.mean(0)) @ B
            self.assertTrue(np.allclose(np.cov(U.T), np.eye(4), atol=1e-8))
            self.assertTrue(np.allclose(np.cov(V.T), np.eye(4), atol=1e-8))
            self.assertTrue(np.allclose(np.cov(U.T, V.T)[:4, 4:], np.diag(rho), atol=1e-8))

    def test_invariant_to_invertible_linear_maps_of_each_view(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, Y, _, _ = tool.make_paired_views(rng, n=300, p=6, q=5)
            Mx = rng.standard_normal((6, 6)) + 3 * np.eye(6)
            My = rng.standard_normal((5, 5)) + 3 * np.eye(5)
            _, _, r0 = tool.cca(X, Y, 5)
            _, _, r1 = tool.cca(X @ Mx + 7.0, Y @ My - 2.0, 5)
            self.assertTrue(np.allclose(r0, r1, atol=1e-8))

    def test_converges_to_population_canonical_correlations(self):
        errs = []
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, Y, _, rho_pop = tool.make_paired_views(rng, n=20000)
            _, _, rho = tool.cca(X, Y, 2)
            errs.append(np.abs(rho - rho_pop[:2]).max())
        self.assertLess(max(errs), 0.03)

    def test_population_formula_closed_form_one_dimension(self):
        # x = a z + sx e, y = b z + sy f  ->  rho = |a b| / sqrt((a^2 + sx^2)(b^2 + sy^2))
        for a, b, sx, sy in ((1.0, 2.0, 0.5, 1.0), (0.3, -1.0, 1.0, 0.2)):
            r = tool.population_canonical_correlations(np.array([[a]]), np.array([[b]]), sx, sy)[0]
            self.assertAlmostEqual(r, abs(a * b) / np.sqrt((a * a + sx * sx) * (b * b + sy * sy)), places=12)

    def test_recovers_shared_latent_that_pca_misses(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, Y, z, _ = tool.make_paired_views(rng, n=2000)
            A, _, _ = tool.cca(X, Y, 2)
            U = (X - X.mean(0)) @ A
            coef, *_ = np.linalg.lstsq(np.c_[U, np.ones(len(U))], z, rcond=None)
            r2 = 1 - (z - np.c_[U, np.ones(len(U))] @ coef).var(0) / z.var(0)
            Zp = np.c_[X, Y] - np.c_[X, Y].mean(0)
            P = Zp @ np.linalg.svd(Zp, full_matrices=False)[2][:2].T
            cp, *_ = np.linalg.lstsq(np.c_[P, np.ones(len(P))], z, rcond=None)
            r2p = 1 - (z - np.c_[P, np.ones(len(P))] @ cp).var(0) / z.var(0)
            self.assertGreater(r2[0], 0.7)               # the stronger shared factor
            self.assertGreater(r2.mean(), 0.5)
            self.assertLess(r2p.max(), 0.2)              # top PCs of pooled features follow the private factors

    def test_ridge_shrinks_correlations(self):
        rng = np.random.default_rng(0)
        X, Y, _, _ = tool.make_paired_views(rng, n=300)
        r = [tool.cca(X, Y, 1, reg=lam)[2][0] for lam in (0.0, 1.0, 10.0, 100.0)]
        self.assertTrue(all(r[i] > r[i + 1] for i in range(3)))


class TestDiagonalCCA(unittest.TestCase):
    def test_support_diagnostic_flags_batch_only_programme(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X1, X2, l1, l2, score = tool.make_two_batches(rng)
            _, _, _, Vt = tool.diagonal_cca(X1, X2, 5)
            v1, v2 = tool.component_support(X1, X2, 5)
            prog = int(np.argmax([abs(np.corrcoef(Vt[j], score)[0, 1]) for j in range(5)]))
            self.assertLess(v1[prog], 2.0)               # near noise level in the batch without the programme
            self.assertGreater(v2[prog], 10.0)
            keep = tool.select_shared_components(X1, X2, 5)
            self.assertNotIn(prog, keep)
            self.assertEqual(len(keep), 2)               # three types span two shared dimensions

    def test_selected_components_integrate(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X1, X2, l1, l2, score = tool.make_two_batches(rng)
            keep = tool.select_shared_components(X1, X2, 5)
            E1, E2 = tool.diagonal_cca(X1, X2, 5, keep)[:2]
            P1, P2 = tool.pooled_pca(X1, X2, 5)
            self.assertGreater(tool.label_transfer_accuracy(E1, E2, l1, l2), 0.95)
            self.assertLess(tool.max_abs_corr_with(E2, score), 0.4)
            self.assertGreater(tool.max_abs_corr_with(P2, score), 0.8)
            self.assertGreater(tool.batch_mixing(E1, E2), tool.batch_mixing(P1, P2) + 0.1)

    def test_invariant_to_gene_scale_and_offset_per_dataset(self):
        rng = np.random.default_rng(4)
        X1, X2, *_ = tool.make_two_batches(rng)
        a = tool.diagonal_cca(X1, X2, 3)[2]
        b = tool.diagonal_cca(X1 * rng.uniform(0.2, 5, X1.shape[1]) + 10, X2 * 3 - 1, 3)[2]
        self.assertTrue(np.allclose(a, b, rtol=1e-8))

    def test_batch_mixing_bounds(self):
        rng = np.random.default_rng(0)
        A = rng.standard_normal((100, 3))
        B = rng.standard_normal((100, 3))
        self.assertGreater(tool.batch_mixing(A, B), 0.85)
        self.assertEqual(tool.batch_mixing(A, B + 100.0), 0.0)


if __name__ == "__main__":
    unittest.main()
