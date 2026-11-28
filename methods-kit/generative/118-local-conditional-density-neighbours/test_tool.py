import unittest

import numpy as np

import tool


class LocalDensityTests(unittest.TestCase):
    def test_nearest_rows_define_the_density_and_ties_use_input_order(self):
        outcomes = tool.neighbour_outcomes([[0], [1], [2], [3]], [0, 2, 4, 6], [1.5], 2)
        np.testing.assert_array_equal(outcomes, [2, 4])
        normal_component = 1 / np.sqrt(2 * np.pi)
        self.assertAlmostEqual(tool.density([2], outcomes, 1)[0],
                               normal_component * (1 + np.exp(-2)) / 2)

    def test_samples_match_mixture_moments(self):
        for seed in (1, 7, 10):
            draws = tool.sample([-1, 3], 0.5, 20000, np.random.default_rng(seed))
            self.assertAlmostEqual(draws.mean(), 1, delta=0.06)
            self.assertAlmostEqual(draws.var(), 4.25, delta=0.12)
