import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestSpectral(unittest.TestCase):
    def test_zero_eigenvalues_count_components(self):
        for sizes in ([3, 4], [2, 5, 6], [4, 4, 4, 4]):
            n = sum(sizes)
            A = np.zeros((n, n))
            s = 0
            for m in sizes:
                A[s:s + m, s:s + m] = 1.0
                s += m
            np.fill_diagonal(A, 0)
            vals, _ = tool.laplacian_spectrum(A)
            self.assertEqual(int(np.sum(vals < 1e-9)), len(sizes))

    def test_spectrum_in_zero_two_and_complete_graph_closed_form(self):
        n = 8
        A = np.ones((n, n)) - np.eye(n)
        vals, _ = tool.laplacian_spectrum(A)
        self.assertAlmostEqual(vals[0], 0.0, places=10)
        np.testing.assert_allclose(vals[1:], n / (n - 1.0), atol=1e-10)   # K_n: 0 and n/(n-1)
        X = np.random.default_rng(0).normal(size=(80, 5))
        v, _ = tool.laplacian_spectrum(tool.knn_graph(X, 6))
        self.assertGreaterEqual(v.min(), -1e-10)
        self.assertLessEqual(v.max(), 2 + 1e-10)

    def test_eigengap_recovers_planted_k(self):
        for seed, k in enumerate([3, 4, 5, 6]):
            X, truth = tool.make_blobs(np.random.default_rng(seed), k, 50, 10, 2.0)
            A = tool.knn_graph(X, 10)
            vals, _ = tool.laplacian_spectrum(A)
            self.assertEqual(tool.eigengap_k(vals), k)
            lab = tool.spectral_cluster(A, k, np.random.default_rng(seed))
            self.assertGreater(tool.ari(lab, truth), 0.95)

    def test_rings_spectral_beats_kmeans(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            R, rt = tool.make_rings(rng)
            A = tool.knn_graph(R, 10)
            self.assertGreater(tool.ari(tool.spectral_cluster(A, 2, rng), rt), 0.95)
            self.assertLess(tool.ari(tool.kmeans(R, 2, rng)[0], rt), 0.3)

    def test_disconnected_graph_embeds_each_component_to_one_orthogonal_point(self):
        # NJW mechanism: with k components the first k eigenvectors span the component
        # indicators, so after row normalisation each component collapses to one unit vector.
        for seed, sizes in enumerate(([10, 15, 12], [8, 8, 20, 9])):
            rng = np.random.default_rng(seed)
            n, k = sum(sizes), len(sizes)
            truth = np.repeat(np.arange(k), sizes)
            A = np.where(truth[:, None] == truth[None, :], (rng.random((n, n)) < 0.6) * 1.0, 0.0)
            A = np.triu(A, 1)
            A = A + A.T
            for c in range(k):                      # chain inside each block keeps it connected
                idx = np.nonzero(truth == c)[0]
                A[idx[:-1], idx[1:]] = A[idx[1:], idx[:-1]] = 1.0
            _, V = tool.laplacian_spectrum(A, k)
            U = V / np.linalg.norm(V, axis=1, keepdims=True)
            np.testing.assert_allclose(np.linalg.norm(U, axis=1), 1.0, atol=1e-10)
            centres = np.array([U[truth == c].mean(0) for c in range(k)])
            for c in range(k):
                np.testing.assert_allclose(U[truth == c], np.repeat(centres[c:c + 1], sizes[c], 0), atol=1e-6)
            np.testing.assert_allclose(centres @ centres.T, np.eye(k), atol=1e-6)
            self.assertEqual(tool.ari(tool.spectral_cluster(A, k, rng), truth), 1.0)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertEqual(out["zero_eigenvalues_of_3_component_graph"], 3)


if __name__ == "__main__":
    unittest.main()
