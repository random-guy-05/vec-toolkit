import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_counts_use_samples(self):
        neighbors = np.array([[1, 2], [0, 3], [0, 3], [1, 2]])
        sample = np.array([0, 1, 1, 2])
        result = tool.neighbourhood_counts(neighbors, np.array([0, 3]), sample, 3)
        np.testing.assert_array_equal(result, [[1, 2, 0], [0, 2, 1]])

    def test_neighborhood_effect_sign_tracks_condition(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            conditions = np.repeat([0, 1], 6)
            totals = np.full(12, 800)
            counts = rng.binomial(totals, np.where(conditions, 0.3, 0.1))[None, :]
            beta, _, p = tool.da_test(counts, totals, conditions)
            reverse, _, reversed_p = tool.da_test(counts, totals, 1 - conditions)
            self.assertGreater(beta[0], 0.8)
            self.assertLess(p[0], 0.001)
            np.testing.assert_allclose(beta, -reverse)
            np.testing.assert_allclose(p, reversed_p)
