import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestLaplacianEigenmaps(unittest.TestCase):
    def test_closed_form_spectra(self):
        for n in (12, 25, 40):
            _, w, nz = tool.laplacian_eigenmaps(tool.cycle_adjacency(n), n - 1)
            self.assertTrue(np.allclose(w, tool.cycle_normalised_eigenvalues(n), atol=1e-10))
            self.assertEqual(nz, 1)
            _, w, _ = tool.laplacian_eigenmaps(tool.path_adjacency(n), n - 1)
            self.assertTrue(np.allclose(w, tool.path_normalised_eigenvalues(n), atol=1e-10))

    def test_path_graph_fiedler_vector_is_cosine(self):
        n = 30
        Y, w, _ = tool.laplacian_eigenmaps(tool.path_adjacency(n), 1)
        ref = np.cos(np.pi * (np.arange(n) + 0.5) / n)        # eigenvector of the path Laplacian
        self.assertAlmostEqual(abs(np.corrcoef(Y[:, 0], ref)[0, 1]), 1.0, places=2)

    def test_generalised_eigenproblem_and_constraints(self):
        rng = np.random.default_rng(0)
        X = rng.standard_normal((80, 4))
        W = tool.knn_graph(X, 6, sigma=2.0)
        deg = W.sum(1)
        Y, w, _ = tool.laplacian_eigenmaps(W, 3)
        L = np.diag(deg) - W
        for j in range(3):
            self.assertTrue(np.allclose(L @ Y[:, j], w[j + 1] * deg * Y[:, j], atol=1e-9))   # L y = lambda D y
        G = Y.T @ (deg[:, None] * Y)
        self.assertTrue(np.allclose(G, np.eye(3), atol=1e-9))                                # Y^T D Y = I
        self.assertTrue(np.allclose(Y.T @ deg, 0, atol=1e-9))                                # orthogonal to the trivial vector
        for j in range(3):                                                                    # Rayleigh quotient
            self.assertAlmostEqual(tool.dirichlet_energy(W, Y[:, j]), w[j + 1], places=9)

    def test_components_counted_by_zero_eigenvalues(self):
        for comps in (2, 3, 4):
            blocks = []
            rng = np.random.default_rng(comps)
            for c in range(comps):
                blocks.append(rng.standard_normal((30, 5)) + 100.0 * c)
            W = tool.knn_graph(np.vstack(blocks), 5)
            self.assertEqual(tool.laplacian_eigenmaps(W, 1)[2], comps)

    def test_fiedler_splits_two_communities(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X = np.vstack([rng.standard_normal((80, 6)), rng.standard_normal((80, 6)) + 5.0 * np.eye(6)[0]])
            lab = np.r_[np.zeros(80), np.ones(80)] == 1
            Y, w, _ = tool.laplacian_eigenmaps(tool.knn_graph(X, 8), 2)
            acc = max(np.mean((Y[:, 0] > 0) == lab), np.mean((Y[:, 0] > 0) != lab))
            self.assertGreater(acc, 0.93)
            self.assertLess(w[1], 0.5 * w[2])                  # clear spectral gap after the split

    def test_ring_embeds_as_circle(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            th = np.sort(rng.uniform(0, 2 * np.pi, 250))
            X = 4 * np.c_[np.cos(th), np.sin(th), 0 * th] + 0.1 * rng.standard_normal((250, 3))
            Y, _, _ = tool.laplacian_eigenmaps(tool.knn_graph(X, 8), 2)
            rad = np.hypot(Y[:, 0], Y[:, 1])
            self.assertLess(rad.std() / rad.mean(), 0.15)
            ang = np.arctan2(Y[:, 1], Y[:, 0])
            r = max(abs(np.exp(1j * (ang - th)).mean()), abs(np.exp(1j * (ang + th)).mean()))
            self.assertGreater(r, 0.97)

    def test_isolated_cell_rejected(self):
        W = tool.path_adjacency(5)
        W[4, :] = W[:, 4] = 0
        with self.assertRaises(ValueError):
            tool.laplacian_eigenmaps(W)

    def test_demo(self):
        self.assertEqual(tool.run_demo(2)["two_communities"]["zero_eigenvalues_when_the_populations_are_far_apart"], 2)


if __name__ == "__main__":
    unittest.main()
