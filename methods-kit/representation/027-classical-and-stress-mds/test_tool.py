import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestMDS(unittest.TestCase):
    def test_classical_exact_on_euclidean(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X = rng.standard_normal((60, 3)) * [3, 2, 1]
            D = tool.pairwise(X)
            Y, w = tool.classical_mds(D, 3)
            self.assertTrue(np.allclose(tool.pairwise(Y), D, atol=1e-9))
            self.assertLess(tool.procrustes_error(X, Y), 1e-9)
            self.assertTrue(np.all(w > -1e-9))
            self.assertEqual(int(np.sum(w > 1e-9)), 3)

    def test_classical_equals_pca_scores(self):
        rng = np.random.default_rng(1)
        X = rng.standard_normal((80, 5)) * [4, 3, 2, 1, 0.5]
        Y, _ = tool.classical_mds(tool.pairwise(X), 2)
        Xc = X - X.mean(0)
        U, s, Vt = np.linalg.svd(Xc, full_matrices=False)
        pca = Xc @ Vt[:2].T
        for j in range(2):
            self.assertAlmostEqual(abs(np.corrcoef(Y[:, j], pca[:, j])[0, 1]), 1.0, places=8)

    def test_double_centring_ignores_translation_and_scaling_works(self):
        rng = np.random.default_rng(2)
        X = rng.standard_normal((40, 3))
        D = tool.pairwise(X)
        Y1, _ = tool.classical_mds(D, 3)
        Y2, _ = tool.classical_mds(2.5 * D, 3)
        self.assertTrue(np.allclose(tool.pairwise(Y2), 2.5 * tool.pairwise(Y1), atol=1e-9))

    def test_smacof_monotone_and_not_worse_than_start(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X = rng.standard_normal((70, 6)) * [3, 2, 1.5, 1, 0.8, 0.5]
            D = tool.pairwise(X)
            Y, h = tool.smacof(D, 2, max_iter=150)
            self.assertTrue(np.all(np.diff(h) <= 1e-9 * h[0]))
            self.assertLess(h[-1], h[0])                                      # strictly better than classical here
            self.assertAlmostEqual(h[-1], tool.raw_stress(D, Y), places=9)

    def test_smacof_fixed_point_on_exact_solution(self):
        rng = np.random.default_rng(3)
        X = rng.standard_normal((50, 2))
        D = tool.pairwise(X)
        Y, h = tool.smacof(D, 2, init=X, max_iter=10)
        self.assertLess(h[-1], 1e-18)
        self.assertLess(tool.procrustes_error(X, Y), 1e-8)

    def test_smacof_recovers_from_random_start(self):
        rng = np.random.default_rng(4)
        X = rng.standard_normal((50, 2))
        D = tool.pairwise(X)
        best = min(tool.raw_stress(D, tool.smacof(D, 2, init=np.random.default_rng(s).standard_normal((50, 2)), max_iter=500)[0]) for s in range(5))
        self.assertLess(best, 1e-4)

    def test_smacof_beats_classical_on_non_euclidean(self):
        rng = np.random.default_rng(5)
        t = np.sort(rng.uniform(1.5, 4.2 * np.pi, 150))
        roll = np.c_[t * np.cos(t), rng.uniform(0, 8, 150), t * np.sin(t)]
        G = tool.geodesic_like_dissimilarity(roll, 8)
        Yc, w = tool.classical_mds(G, 2)
        Ys, _ = tool.smacof(G, 2)
        self.assertLess(w.min(), 0)
        self.assertLess(tool.normalised_stress(G, Ys), tool.normalised_stress(G, Yc))

    def test_demo(self):
        out = tool.run_demo(1)
        self.assertLess(out["exactly_euclidean_input"]["classical_stress"], 1e-8)
        self.assertTrue(out["euclidean_6d_squeezed_into_2d"]["smacof_never_increased_stress"])


if __name__ == "__main__":
    unittest.main()
