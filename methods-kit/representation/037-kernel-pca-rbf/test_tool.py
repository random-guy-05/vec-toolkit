import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestKernelPCA(unittest.TestCase):
    def test_centring_equals_gram_of_centred_features(self):
        for seed in range(3):
            X = np.random.default_rng(seed).standard_normal((40, 3))
            F = tool.poly2_features(X)
            Fc = F - F.mean(0)
            self.assertTrue(np.allclose(F @ F.T, tool.kernel(X, X, "poly", degree=2, coef0=1.0)))
            self.assertTrue(np.allclose(tool.centre_kernel(F @ F.T), Fc @ Fc.T))

    def test_linear_kernel_reproduces_pca(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = rng.standard_normal((60, 5)) @ rng.standard_normal((5, 5))
            m = tool.KernelPCA(3, "linear").fit(X)
            P = tool.pca_scores(X, 3)
            self.assertTrue(np.allclose(np.abs(m.scores_), np.abs(P), atol=1e-8))
            self.assertTrue(np.allclose(m.explained_variance_, P.var(0), rtol=1e-8))

    def test_poly_kernel_matches_explicit_feature_pca(self):
        for seed in range(3):
            X = np.random.default_rng(seed).standard_normal((70, 4))
            m = tool.KernelPCA(4, "poly", degree=2, coef0=1.0).fit(X)
            P = tool.pca_scores(tool.poly2_features(X), 4)
            self.assertTrue(np.allclose(np.abs(m.scores_), np.abs(P), atol=1e-7))

    def test_out_of_sample_matches_explicit_projection(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, Xn = rng.standard_normal((60, 3)), rng.standard_normal((15, 3))
            m = tool.KernelPCA(3, "poly", degree=2, coef0=1.0).fit(X)
            F, Fn = tool.poly2_features(X), tool.poly2_features(Xn)
            Vt = np.linalg.svd(F - F.mean(0), full_matrices=False)[2][:3]
            ref = (Fn - F.mean(0)) @ Vt.T
            self.assertTrue(np.allclose(np.abs(m.transform(Xn)), np.abs(ref), atol=1e-7))
            self.assertTrue(np.allclose(m.transform(X), m.scores_, atol=1e-9))

    def test_rbf_trace_closed_form(self):
        # trace(H K H) = n - sum(K) / n for a kernel with k(x, x) = 1
        for seed in range(3):
            X = np.random.default_rng(seed).standard_normal((50, 4))
            m = tool.KernelPCA(2, "rbf", gamma=0.3).fit(X)
            K = tool.kernel(X, X, "rbf", gamma=0.3)
            self.assertAlmostEqual(m.eigenvalues_.sum(), 50 - K.sum() / 50, places=8)

    def test_rbf_invariant_to_rotation_and_translation(self):
        rng = np.random.default_rng(1)
        X = rng.standard_normal((50, 4))
        Q, _ = np.linalg.qr(rng.standard_normal((4, 4)))
        a = tool.KernelPCA(3, "rbf", gamma=0.2).fit(X).eigenvalues_[:3]
        b = tool.KernelPCA(3, "rbf", gamma=0.2).fit(X @ Q + 5.0).eigenvalues_[:3]
        self.assertTrue(np.allclose(a, b, rtol=1e-8))

    def test_rbf_separates_nested_populations_linear_does_not(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, lab = tool.make_nested_populations(rng)
            g = 10 * tool.median_gamma(X)
            m = tool.KernelPCA(1, "rbf", gamma=g).fit(X)
            self.assertGreater(tool.best_threshold_accuracy(m.scores_[:, 0], lab), 0.97)
            P = tool.pca_scores(X, 3)
            self.assertLess(max(tool.best_threshold_accuracy(P[:, j], lab) for j in range(3)), 0.8)

    def test_large_bandwidth_tends_to_quadratic_features(self):
        # small gamma: exp(-g d^2) ~ 1 - g d^2 + g^2 d^4 / 2, so a radius-squared component appears
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, lab = tool.make_nested_populations(rng)
            m = tool.KernelPCA(6, "rbf", gamma=0.1 * tool.median_gamma(X)).fit(X)
            r2 = (X[:, :3] ** 2).sum(1)
            self.assertGreater(max(abs(np.corrcoef(m.scores_[:, j], r2)[0, 1]) for j in range(6)), 0.9)

    def test_spectrum_flattens_as_gamma_grows(self):
        rng = np.random.default_rng(0)
        X, _ = tool.make_nested_populations(rng)
        g0 = tool.median_gamma(X)
        share = []
        for mult in (0.1, 1, 10, 100):
            ev = tool.KernelPCA(5, "rbf", gamma=g0 * mult).fit(X).eigenvalues_
            share.append(ev[:5].sum() / ev.sum())
        self.assertTrue(all(share[i] > share[i + 1] for i in range(3)))

    def test_fit_threshold_brute_force(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            s = rng.standard_normal(40)
            lab = (s + rng.standard_normal(40) > 0).astype(int)
            t, above, acc = tool.fit_threshold(s, lab)
            brute = max(max(np.mean((s > c) == lab), np.mean((s <= c) == lab)) for c in np.r_[s, s.min() - 1])
            self.assertAlmostEqual(acc, brute)
            self.assertAlmostEqual(np.mean(np.where(s > t, above, 1 - above) == lab), acc)


if __name__ == "__main__":
    unittest.main()
