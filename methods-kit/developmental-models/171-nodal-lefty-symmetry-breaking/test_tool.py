import unittest

import numpy as np

import tool


class LateralBiasTests(unittest.TestCase):
    def test_reflection_equivariance(self):
        for seed in range(3):
            start = np.random.default_rng(seed).uniform(0.02, 0.03, 60)
            cue = np.zeros_like(start)
            cue[8:14] = 0.9
            left, _ = tool.evolve(start, 0 * start, cue)
            right, _ = tool.evolve(start[::-1], 0 * start, cue[::-1])
            np.testing.assert_allclose(left, right[::-1], rtol=1e-11, atol=1e-13)
            self.assertGreater(tool.asymmetry(left), 0.5)

    def test_symmetric_initial_conditions_stay_symmetric(self):
        start = np.full(60, 0.05)
        active, inhibitor = tool.evolve(start, 0 * start, 0 * start)
        np.testing.assert_allclose(active, active[::-1])
        np.testing.assert_allclose(inhibitor, inhibitor[::-1])
        self.assertEqual(tool.asymmetry([2, 1, 100, 1, 2]), 0.0)
