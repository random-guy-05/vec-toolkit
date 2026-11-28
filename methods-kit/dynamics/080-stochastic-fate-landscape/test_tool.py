import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_two_stable_wells_and_stationary_total_variance(self):
        s = 1 / np.sqrt(2)
        np.testing.assert_allclose(tool.potential(np.array([s, -s, 0]), np.array([-s, s, 0])), [0, 0, 0.25], atol=1e-14)
        for seed in range(3):
            samples = tool.simulate(4500, 320, 0.10, 0.02, np.random.default_rng(seed))
            total = samples.sum(axis=1) / np.sqrt(2)
            self.assertAlmostEqual(total.var(), 0.10, delta=0.012)
            difference = np.diff(samples, axis=1)[:, 0] / np.sqrt(2)
            self.assertGreater(np.mean(abs(difference) > 0.65), 0.65)
            self.assertAlmostEqual(np.mean(difference > 0), 0.5, delta=0.04)

    def test_dense_bins_have_low_inferred_potential(self):
        points = np.array([[0.1, 0.1]] * 20 + [[1.1, 1.1]] * 3)
        bins = ([0, 1, 2], [0, 1, 2])
        result = tool.occupancy_landscape(points, bins, 0.2)
        self.assertAlmostEqual(result[0, 0], 0)
        self.assertAlmostEqual(result[1, 1], 0.2 * np.log(20.5 / 3.5))
