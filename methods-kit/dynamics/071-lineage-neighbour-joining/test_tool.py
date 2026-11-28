import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestLineageNJ(unittest.TestCase):
    def test_nj_recovers_any_tree_from_exact_tree_metric(self):
        for seed in range(6):
            rng = np.random.default_rng(seed)
            n = int(rng.integers(5, 40))
            t = tool.random_tree(n, rng)
            D = tool.tree_metric(t, n, rng)
            est = tool.splits_from_joins(tool.neighbour_joining(D), n)
            self.assertEqual(est, tool.splits_from_nested(t, n))

    def test_nj_branch_lengths_on_four_taxa(self):
        # tree ((0,1),(2,3)) with leaf branches 1,2,3,4 and internal edge 5
        L = [1.0, 2.0, 3.0, 4.0]
        D = np.zeros((4, 4))
        for i in range(4):
            for j in range(4):
                if i != j:
                    D[i, j] = L[i] + L[j] + (5.0 if (i < 2) != (j < 2) else 0.0)
        joins = tool.neighbour_joining(D)
        a, b, _, la, lb = joins[0]
        self.assertEqual({a, b} in ({0, 1}, {2, 3}), True)
        self.assertAlmostEqual(la, L[a])
        self.assertAlmostEqual(lb, L[b])


    def test_categorical_distance_uses_jointly_observed_calls(self):
        calls = np.array([[0, 3, 3, 5, -1], [0, 0, 3, 7, 2], [0, -1, 3, 5, 4]])
        distance = tool.categorical_distance(calls)
        np.testing.assert_allclose(distance, [[0, 1 / 2, 0], [1 / 2, 0, 1 / 2], [0, 1 / 2, 0]])
        with self.assertRaises(ValueError):
            tool.categorical_distance([[0, -1], [-1, 3], [0, 3]])

    def test_robinson_foulds_bounds(self):
        rng = np.random.default_rng(4)
        n = 50
        t = tool.random_tree(n, rng)
        s = tool.splits_from_nested(t, n)
        self.assertEqual(len(s), n - 3)
        self.assertEqual(tool.robinson_foulds(s, s, n), 0.0)
        rf_rand = [tool.robinson_foulds(s, tool.splits_from_nested(tool.random_tree(n, rng), n), n) for _ in range(5)]
        self.assertGreater(min(rf_rand), 0.85)


    def test_complete_clade_indicators_recover_tree(self):
        for seed in range(6):
            n = 18
            tree = tool.random_tree(n, np.random.default_rng(seed))
            calls = tool.tree_feature_matrix(tree, n)
            distances = tool.categorical_distance(calls)
            reconstructed = tool.splits_from_joins(tool.neighbour_joining(distances), n)
            self.assertEqual(reconstructed, tool.splits_from_nested(tree, n))


if __name__ == "__main__":
    unittest.main()
