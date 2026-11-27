import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestPareto(unittest.TestCase):
    def test_front_definitions(self):
        for seed in (1, 2, 3):
            _, X = tool.make_board(seed)
            f = tool.nondominated_sort(X)
            for i in range(len(X)):
                doms = [j for j in range(len(X)) if tool.dominates(X[j], X[i])]
                if f[i] == 1:
                    self.assertEqual(doms, [])
                else:
                    self.assertTrue(any(f[j] == f[i] - 1 for j in doms))
                    self.assertFalse(any(f[j] >= f[i] for j in doms))

    def test_weight_winners_on_front1(self):
        for seed in (4, 5, 6):
            _, X = tool.make_board(seed)
            f = tool.nondominated_sort(X)
            for i in tool.weight_winners(X, 2000, np.random.default_rng(seed)):
                self.assertEqual(f[i], 1)

    def test_monotone_invariance(self):
        _, X = tool.make_board(7)
        Y = X.copy()
        Y[:, 0] = np.exp(Y[:, 0] / 20)
        Y[:, 3] = 2 * Y[:, 3] + 5
        np.testing.assert_array_equal(tool.nondominated_sort(X), tool.nondominated_sort(Y))

    def test_dominated_row_does_not_change_front1(self):
        _, X = tool.make_board(8)
        f = tool.nondominated_sort(X)
        Z = np.vstack([X, X.min(0) - 1])
        g = tool.nondominated_sort(Z)
        np.testing.assert_array_equal(g[:-1] == 1, f == 1)
        self.assertGreater(g[-1], 1)

    def test_known_small(self):
        X = np.array([[3, 1], [1, 3], [2, 2], [1, 1], [0.5, 0.5]], float)
        np.testing.assert_array_equal(tool.nondominated_sort(X), [1, 1, 1, 2, 3])
        c = tool.crowding(X[:3])
        self.assertTrue(np.isinf(c[0]) and np.isinf(c[1]))
        self.assertAlmostEqual(c[2], 2.0)


if __name__ == "__main__":
    unittest.main()
