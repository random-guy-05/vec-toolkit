import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_mass_conservation_and_positivity_with_variable_drift(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            n = 40
            density = rng.random(n)
            velocity = rng.uniform(-1, 1, n - 1)
            update = tool.advance_density(density, velocity, 0, 0.025, 0.01)
            self.assertAlmostEqual(update.sum(), density.sum())
            self.assertTrue(np.all(update >= 0))

    def test_uniform_growth_comes_from_exact_euler_multiplier(self):
        density = np.array([1.0, 2, 3])
        update = tool.advance_density(density, [0, 0], 0.3, 0.1, 0.05)
        np.testing.assert_allclose(update, density * 1.015)
        with self.assertRaises(ValueError):
            tool.advance_density(density, [-2, 2], 0.3, 0.1, 0.03)
