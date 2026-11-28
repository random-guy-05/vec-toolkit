import unittest

import numpy as np

import tool


class VertexTests(unittest.TestCase):
    def test_analytic_gradient(self):
        cells = [[0, 1, 2, 3], [1, 4, 5, 2]]
        for seed in range(3):
            points = np.array([[0, 0], [1, 0], [1, 1], [0, 1], [2, 0], [2, 1]], float)
            points += np.random.default_rng(seed).normal(0, 0.03, points.shape)
            energy, gradient = tool.energy_gradient(points, cells)
            epsilon = 1e-6
            for index in np.ndindex(points.shape):
                perturb = np.zeros_like(points)
                perturb[index] = epsilon
                plus, _ = tool.energy_gradient(points + perturb, cells)
                minus, _ = tool.energy_gradient(points - perturb, cells)
                self.assertAlmostEqual(gradient[index], (plus - minus) / (2 * epsilon), places=8)
            np.testing.assert_allclose(gradient.sum(axis=0), 0, atol=1e-12)
            _, history = tool.relax(points, cells)
            self.assertTrue(np.all(np.diff(history) <= 0))
            self.assertLess(history[-1], 0.6 * energy)
