import unittest

import numpy as np

import tool


class PersistentWalkTests(unittest.TestCase):
    def test_ballistic_walk(self):
        lags = [1, 5, 15]
        for seed in range(3):
            tracks = tool.simulate(np.random.default_rng(seed), 20, 20, 2.0, 0.0)
            np.testing.assert_allclose(tool.mean_squared_displacement(tracks, lags),
                                       4 * np.square(lags))

    def test_simulation_agrees_with_turning_correlation(self):
        lags = [1, 4, 20]
        for seed in range(3):
            tracks = tool.simulate(np.random.default_rng(seed), 1800, 32, 1.0, 1.2)
            np.testing.assert_allclose(tool.mean_squared_displacement(tracks, lags),
                                       tool.expected_msd(lags, 1.0, 1.2), rtol=0.045)
