import unittest

import numpy as np

import tool


class FourierCountingTests(unittest.TestCase):
    def test_period_and_scaling(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            n = 100 + 2 * seed
            x = np.arange(n)
            cycles = 7 + seed
            profile = 0.05 * x + 5 + np.cos(2 * np.pi * cycles * x / n + rng.uniform(0, 2 * np.pi))
            result = tool.dominant_period(profile + rng.normal(0, 0.1, n), 2.5)
            self.assertEqual(result[0], cycles)
            self.assertAlmostEqual(result[1], n * 2.5 / cycles)

    def test_linear_profile_has_no_peak(self):
        with self.assertRaises(ValueError):
            tool.dominant_period(np.arange(40), 1)
