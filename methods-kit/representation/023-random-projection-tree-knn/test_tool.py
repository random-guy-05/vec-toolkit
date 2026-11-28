import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestRPForest(unittest.TestCase):
    def test_brute_force_reference(self):
        rng = np.random.default_rng(0)
        X = rng.standard_normal((120, 4))
        D = np.linalg.norm(X[:, None] - X[None], axis=2)
        np.fill_diagonal(D, np.inf)
        ref = np.argsort(D, axis=1)[:, :7]
        self.assertTrue(np.array_equal(tool.brute_knn(X, 7, chunk=50), ref))

    def test_leaves_are_balanced_and_bounded(self):
        rng = np.random.default_rng(1)
        X = rng.standard_normal((1000, 10))
        leaf = tool.build_tree(X, 30, np.random.default_rng(2))
        sizes = np.bincount(leaf)
        self.assertLessEqual(sizes.max(), 30)
        self.assertGreaterEqual(sizes.min(), 15)         # median splits halve until <= 30

    def test_one_leaf_is_exact(self):
        rng = np.random.default_rng(2)
        X = rng.standard_normal((200, 8))
        idx, _, nc = tool.forest_knn(X, 10, n_trees=1, leaf_size=500)
        self.assertEqual(tool.recall(idx, tool.brute_knn(X, 10)), 1.0)
        self.assertTrue(np.all(nc == 199))

    def test_recall_monotone_in_trees(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.make_data(rng, 800, 30)
            exact = tool.brute_knn(X, 10)
            rec = [tool.recall(tool.forest_knn(X, 10, T, 25, seed=seed)[0], exact) for T in (1, 3, 9)]
            self.assertLessEqual(rec[0], rec[1])         # prefix property: candidate sets only grow
            self.assertLessEqual(rec[1], rec[2])
            self.assertGreater(rec[2], rec[0] + 0.1)

    def test_candidates_only_grow_and_beat_random_baseline(self):
        rng = np.random.default_rng(4)
        X = tool.make_data(rng, 800, 30)
        exact = tool.brute_knn(X, 10)
        idx, _, nc = tool.forest_knn(X, 10, 6, 25, seed=1)
        # random candidate sets of the same size would find a fraction nc / (n - 1) of the true neighbours
        self.assertGreater(tool.recall(idx, exact), 3 * nc.mean() / 799)

    def test_returned_distances_are_exact_and_sorted(self):
        rng = np.random.default_rng(5)
        X = rng.standard_normal((300, 6))
        idx, dist, _ = tool.forest_knn(X, 5, 4, 20)
        ok = idx >= 0
        self.assertTrue(np.allclose(dist[ok], np.linalg.norm(X[np.nonzero(ok)[0].repeat(1)] - X[idx[ok]], axis=1)))
        self.assertTrue(np.all(np.diff(dist, axis=1) >= 0))

    def test_deterministic(self):
        rng = np.random.default_rng(6)
        X = rng.standard_normal((200, 5))
        a = tool.forest_knn(X, 5, 3, 20, seed=9)[0]
        b = tool.forest_knn(X, 5, 3, 20, seed=9)[0]
        self.assertTrue(np.array_equal(a, b))

    def test_demo(self):
        out = tool.run_demo(1)
        self.assertGreater(out["by_number_of_trees_leaf_20"]["trees_16"]["recall"], out["by_number_of_trees_leaf_20"]["trees_1"]["recall"])


if __name__ == "__main__":
    unittest.main()
