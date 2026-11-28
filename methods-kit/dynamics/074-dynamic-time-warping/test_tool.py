import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_repeated_observations_are_matched_at_zero_cost(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            a = rng.normal(size=(10, 3))
            b = np.repeat(a, rng.integers(1, 4, size=len(a)), axis=0)
            cost, path = tool.dtw(a, b)
            self.assertAlmostEqual(cost, 0)
            self.assertEqual(tuple(path[0]), (0, 0))
            self.assertEqual(tuple(path[-1]), (len(a) - 1, len(b) - 1))
            np.testing.assert_array_equal(np.unique(path[:, 1]), np.arange(len(b)))

    def test_zero_window_equals_fixed_pairing(self):
        a, b = [2, 3, 4], [1, 3, 6]
        cost, path = tool.dtw(a, b, window=0)
        self.assertEqual(cost, 5)
        np.testing.assert_array_equal(path, [[0, 0], [1, 1], [2, 2]])
