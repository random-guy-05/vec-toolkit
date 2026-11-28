import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("spatial_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _ari_pairs(a, b):
    """Brute-force ARI by enumerating pairs."""
    n = len(a)
    same_a = a[:, None] == a[None, :]
    same_b = b[:, None] == b[None, :]
    iu = np.triu_indices(n, 1)
    sa, sb = same_a[iu], same_b[iu]
    n11, n_a, n_b, npairs = np.sum(sa & sb), np.sum(sa), np.sum(sb), len(sa)
    exp = n_a * n_b / npairs
    return (n11 - exp) / (0.5 * (n_a + n_b) - exp)


class TestNiches(unittest.TestCase):
    def test_composition_chain_exact_and_rows_sum_to_one(self):
        xy = np.column_stack([np.arange(12.0), np.zeros(12)])
        types = np.tile([0, 1], 6)
        comp = tool.neighbourhood_composition(xy, types, 2, 2)
        self.assertTrue(np.allclose(comp.sum(1), 1))
        interior = comp[1:-1]
        self.assertTrue(np.allclose(interior[types[1:-1] == 0], [0, 1]))
        self.assertTrue(np.allclose(interior[types[1:-1] == 1], [1, 0]))
        withself = tool.neighbourhood_composition(xy, types, 2, 2, include_self=True)
        self.assertTrue(np.allclose(withself[1], [2 / 3, 1 / 3]))

    def test_knn_matches_argsort(self):
        rng = np.random.default_rng(0)
        X = rng.random((300, 2))
        nb = tool.knn_indices(X, 7, chunk=64)
        D = ((X[:, None] - X[None]) ** 2).sum(2)
        np.fill_diagonal(D, np.inf)
        self.assertTrue(np.array_equal(np.sort(nb, 1), np.sort(np.argsort(D, 1)[:, :7], 1)))

    def test_ari_matches_pair_counting_and_invariances(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            a, b = rng.integers(0, 4, 60), rng.integers(0, 3, 60)
            self.assertAlmostEqual(tool.adjusted_rand(a, b), float(_ari_pairs(a, b)), places=10)
        a = np.array([0, 0, 1, 1, 2, 2, 2])
        self.assertAlmostEqual(tool.adjusted_rand(a, (a + 1) % 3 * 5), 1.0)
        rng = np.random.default_rng(1)
        self.assertLess(abs(tool.adjusted_rand(rng.integers(0, 4, 4000), rng.integers(0, 4, 4000))), 0.01)

    def test_kmeans_blobs_and_inertia_monotone(self):
        rng = np.random.default_rng(2)
        c = np.array([[0, 0], [10, 0], [0, 10]])
        X = np.vstack([c[i] + rng.normal(0, 0.3, (50, 2)) for i in range(3)])
        lab, _, _ = tool.kmeans(X, 3, np.random.default_rng(0))
        self.assertEqual(tool.adjusted_rand(lab, np.repeat(np.arange(3), 50)), 1.0)
        inert = [tool.kmeans(X, k, np.random.default_rng(0))[2] for k in (1, 2, 3, 4)]
        self.assertTrue(all(x > y for x, y in zip(inert, inert[1:])))
        self.assertGreater(tool.silhouette(X, lab), 0.9)

    def test_silhouette_matches_loop(self):
        rng = np.random.default_rng(3)
        X = rng.normal(size=(40, 3))
        lab = rng.integers(0, 3, 40)
        D = np.sqrt(((X[:, None] - X[None]) ** 2).sum(2))
        s = []
        for i in range(40):
            own = lab == lab[i]
            a = D[i, own].sum() / (own.sum() - 1) if own.sum() > 1 else 0
            b = min(D[i, lab == j].mean() for j in np.unique(lab) if j != lab[i])
            s.append(0 if own.sum() == 1 else (b - a) / max(a, b))
        self.assertAlmostEqual(tool.silhouette(X, lab), float(np.mean(s)), places=10)

    def test_planted_niches_recovered_and_types_are_not_niches(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            xy, types, niche = tool.synthetic_tissue(1200, rng)
            res = tool.find_niches(xy, types, 5, 15, 4, seed=seed)
            self.assertGreater(tool.adjusted_rand(res["labels"], niche), 0.6)
            self.assertLess(tool.adjusted_rand(types, niche), tool.adjusted_rand(res["labels"], niche) - 0.35)

    def test_no_niches_when_labels_are_shuffled(self):
        rng = np.random.default_rng(5)
        xy, types, niche = tool.synthetic_tissue(1200, rng)
        planted = tool.find_niches(xy, types, 5, 15, None, seed=0)
        null = tool.find_niches(xy, rng.permutation(types), 5, 15, None, seed=0)
        self.assertGreater(max(planted["silhouette_by_k"].values()), max(null["silhouette_by_k"].values()) + 0.05)

    def test_bad_transform(self):
        with self.assertRaises(ValueError):
            tool.transform(np.ones((2, 2)) / 2, "log")


if __name__ == "__main__":
    unittest.main()
