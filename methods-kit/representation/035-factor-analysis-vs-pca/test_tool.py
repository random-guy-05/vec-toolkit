import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestFactorAnalysis(unittest.TestCase):
    def test_em_likelihood_never_decreases(self):
        for seed in range(3):
            X, _, _ = tool.make_fa_data(np.random.default_rng(seed))
            _, _, hist = tool.factor_analysis(X, 3, return_history=True)
            self.assertGreaterEqual(np.min(np.diff(hist)), -1e-8 * abs(hist[0]))
            self.assertGreater(hist[-1], hist[0])

    def test_loglik_matches_direct_density(self):
        rng = np.random.default_rng(0)
        X = rng.standard_normal((30, 4)) @ rng.standard_normal((4, 4))
        X = X - X.mean(0)
        C = np.cov(X.T) + np.eye(4)
        Ci = np.linalg.inv(C)
        direct = sum(-0.5 * (4 * np.log(2 * np.pi) + np.log(np.linalg.det(C)) + x @ Ci @ x) for x in X)
        self.assertAlmostEqual(tool.gaussian_loglik(X.T @ X / len(X), C, len(X)), direct, places=6)

    def test_ppca_closed_form_is_a_stationary_point_of_the_likelihood(self):
        # Tipping & Bishop: the ML sigma^2 is the mean discarded eigenvalue; perturbing it lowers the likelihood
        for seed in range(3):
            X, _, _ = tool.make_fa_data(np.random.default_rng(seed), isotropic=True)
            L, s2 = tool.ppca(X, 3)
            S, n = tool.covariance(X), len(X)
            ll = tool.gaussian_loglik(S, L @ L.T + s2 * np.eye(len(S)), n)
            for f in (0.9, 1.1):
                Lf = tool.pca_loadings(X, 3)[0] * np.sqrt(np.maximum(tool.pca_loadings(X, 3)[1][:3] - f * s2, 0))
                self.assertLess(tool.gaussian_loglik(S, Lf @ Lf.T + f * s2 * np.eye(len(S)), n), ll)

    def test_noise_variances_recovered(self):
        for seed in range(3):
            X, _, psi = tool.make_fa_data(np.random.default_rng(seed), n_cells=2000)
            _, psi_fa = tool.factor_analysis(X, 3)
            self.assertGreater(np.corrcoef(np.log(psi), np.log(psi_fa))[0, 1], 0.95)
            self.assertTrue(np.allclose(psi_fa, psi, rtol=0.25))

    def test_fa_beats_pca_under_gene_specific_noise(self):
        for seed in range(4):
            X, L, _ = tool.make_fa_data(np.random.default_rng(seed))
            a_fa = tool.max_principal_angle(tool.factor_analysis(X, 3)[0], L)
            a_pca = tool.max_principal_angle(tool.pca_loadings(X, 3)[0], L)
            self.assertLess(a_fa, 10.0)
            self.assertGreater(a_pca, a_fa + 10.0)

    def test_fa_and_pca_agree_under_equal_noise(self):
        for seed in range(3):
            X, L, _ = tool.make_fa_data(np.random.default_rng(seed), isotropic=True)
            L_fa = tool.factor_analysis(X, 3)[0]
            U = tool.pca_loadings(X, 3)[0]
            self.assertLess(tool.max_principal_angle(L_fa, U), 2.0)
            self.assertLess(tool.max_principal_angle(U, L), 6.0)

    def test_fa_is_equivariant_to_gene_rescaling_and_pca_is_not(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, _, _ = tool.make_fa_data(rng)
            D = np.exp(rng.uniform(-1.5, 1.5, X.shape[1]))
            L1, psi1 = tool.factor_analysis(X, 3)
            L2, psi2 = tool.factor_analysis(X * D, 3)
            self.assertLess(tool.max_principal_angle(L2 / D[:, None], L1), 0.1)
            self.assertTrue(np.allclose(psi2 / D ** 2, psi1, rtol=1e-3))
            U1 = tool.pca_loadings(X, 3)[0]
            U2 = tool.pca_loadings(X * D, 3)[0]
            self.assertGreater(tool.max_principal_angle(U2 / D[:, None], U1), 5.0)

    def test_principal_angle_closed_form(self):
        A = np.array([[1.0, 0], [0, 0], [0, 0]])
        th = np.radians(30)
        B = np.array([[np.cos(th)], [np.sin(th)], [0.0]])
        self.assertAlmostEqual(tool.max_principal_angle(A[:, :1], B), 30.0, places=8)
        R = np.random.default_rng(0).standard_normal((5, 2))
        self.assertAlmostEqual(tool.max_principal_angle(R, R @ np.array([[2.0, 1], [0, 3]])), 0.0, places=5)


if __name__ == "__main__":
    unittest.main()
