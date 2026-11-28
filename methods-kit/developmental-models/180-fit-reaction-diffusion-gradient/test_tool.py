import unittest

import numpy as np

import tool


class ProfileFitTests(unittest.TestCase):
    def test_closed_form_profiles(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = np.sort(rng.uniform(0, 16, 70)) + 100
            true_length = rng.uniform(1, 7)
            data = 0.2 + 3 * np.exp(-(x - x.min()) / true_length)
            weights = rng.uniform(0.7, 1.5, x.size)
            fit = tool.fit_profile(x, data, (0.5, 12), weights)
            self.assertAlmostEqual(fit["length"], true_length, places=6)
            self.assertAlmostEqual(fit["background"], 0.2, places=6)
            self.assertLess(fit["weighted_residual_sum_squares"], 1e-13)

    def test_flat_profile_is_unidentifiable(self):
        with self.assertRaises(ValueError):
            tool.fit_profile(np.arange(10), np.ones(10), (0.1, 10))
