import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestTSNE(unittest.TestCase):
    def test_perplexity_calibration(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = rng.standard_normal((100, 8)) * rng.uniform(0.5, 3, (100, 1))   # rows with very different local scales
            for perp in (5.0, 20.0, 40.0):
                P, _ = tool.conditional_p(tool.sq_dists(X), perp)
                H = -np.sum(np.where(P > 0, P * np.log(np.where(P > 0, P, 1)), 0.0), axis=1)
                self.assertTrue(np.allclose(np.exp(H), perp, rtol=1e-4))
                self.assertTrue(np.allclose(P.sum(1), 1.0))
                self.assertTrue(np.all(np.diag(P) == 0))

    def test_joint_p_symmetric_and_normalised(self):
        X = np.random.default_rng(0).standard_normal((60, 5))
        P = tool.joint_p(X, 10.0)
        self.assertTrue(np.allclose(P, P.T))
        self.assertAlmostEqual(P.sum(), 1.0, delta=1e-9)

    def test_gradient_matches_finite_differences(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            P = tool.joint_p(rng.standard_normal((30, 6)), 8.0)
            Y = rng.standard_normal((30, 2))
            g = tool.gradient(P, Y)
            for i, c in ((0, 0), (7, 1), (21, 0)):
                Yp, Ym = Y.copy(), Y.copy()
                Yp[i, c] += 1e-6
                Ym[i, c] -= 1e-6
                num = (tool.kl_divergence(P, Yp) - tool.kl_divergence(P, Ym)) / 2e-6
                self.assertAlmostEqual(g[i, c], num, places=6)

    def test_kl_nonnegative_and_decreases(self):
        rng = np.random.default_rng(1)
        X, _ = tool.make_hierarchical_clusters(rng, per=30)
        Y, P, hist = tool.tsne(X, 15, n_iter=300, return_history=True)
        kl = [h[1] for h in hist]
        self.assertGreater(kl[-1], 0)
        self.assertLess(kl[-1], kl[1])
        self.assertLess(kl[-1], tool.kl_divergence(P, np.random.default_rng(0).standard_normal((len(X), 2))))

    def test_clusters_are_separated(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, lab = tool.make_hierarchical_clusters(rng, per=30)
            Y, _ = tool.tsne(X, 15, n_iter=300, seed=seed)
            D = np.sqrt(tool.sq_dists(Y))
            same = lab[:, None] == lab[None, :]
            np.fill_diagonal(same, False)
            self.assertGreater(D[~same & (lab[:, None] != lab[None, :])].mean(), 3 * D[same].mean())

    def test_perplexity_shifts_fragmentation_and_global_structure(self):
        frag_low, frag_high, g_low, g_high = [], [], [], []
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, _ = tool.make_hierarchical_clusters(rng, per=40)
            Ylo, _ = tool.tsne(X, 2, n_iter=300, seed=seed)
            Yhi, _ = tool.tsne(X, 40, n_iter=300, seed=seed)
            frag_low.append(tool.n_components(Ylo))
            frag_high.append(tool.n_components(Yhi))
            g_low.append(tool.pair_distance_correlation(X, Ylo))
            g_high.append(tool.pair_distance_correlation(X, Yhi))
        self.assertGreater(np.mean(frag_low), np.mean(frag_high) + 1)
        self.assertGreater(np.mean(g_high), np.mean(g_low) + 0.1)

    def test_deterministic(self):
        X = np.random.default_rng(5).standard_normal((50, 4))
        a = tool.tsne(X, 8, n_iter=60, seed=3)[0]
        b = tool.tsne(X, 8, n_iter=60, seed=3)[0]
        self.assertTrue(np.array_equal(a, b))

    def test_knn_overlap_bounds(self):
        X = np.random.default_rng(6).standard_normal((60, 3))
        self.assertAlmostEqual(tool.knn_overlap(X, X[:, :3], 5), 1.0)


if __name__ == "__main__":
    unittest.main()
