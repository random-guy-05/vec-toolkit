import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_recovers_quadrature_phase_with_unequal_baselines_and_scales(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            actual = rng.uniform(0, 2 * np.pi, 60)
            scales = rng.uniform(0.5, 4, 2)
            centre = rng.normal(size=2)
            scores = np.column_stack([np.cos(actual), np.sin(actual)]) * scales + centre
            predicted, radius = tool.infer_phase(*scores.T, centre, scales)
            np.testing.assert_allclose(tool.angular_difference(predicted, actual), 0, atol=1e-12)
            np.testing.assert_allclose(radius, 1)

    def test_wraparound_difference(self):
        self.assertAlmostEqual(tool.angular_difference(0.1, 2 * np.pi - 0.1), 0.2)
