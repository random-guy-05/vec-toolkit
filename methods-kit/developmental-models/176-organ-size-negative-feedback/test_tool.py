import unittest

import numpy as np

import tool


class FeedbackTests(unittest.TestCase):
    def test_fixed_point_stability(self):
        for seed in range(3):
            hill = np.random.default_rng(seed).uniform(1, 3)
            params = dict(max_growth=0.75, death=0.25, feedback_scale=500, hill=hill)
            fixed = tool.equilibrium(**params)
            below = tool.growth_trajectory(0.3 * fixed, **params, dt=0.1, steps=500)
            above = tool.growth_trajectory(2 * fixed, **params, dt=0.1, steps=500)
            at = tool.growth_trajectory(fixed, **params, dt=0.1, steps=20)
            self.assertTrue(np.all(np.diff(below) >= 0))
            self.assertTrue(np.all(np.diff(above) <= 0))
            np.testing.assert_allclose(at, fixed)
            np.testing.assert_allclose([below[-1], above[-1]], fixed, rtol=0.002)
