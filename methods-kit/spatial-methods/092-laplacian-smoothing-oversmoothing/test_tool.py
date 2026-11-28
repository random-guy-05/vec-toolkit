import unittest

import numpy as np

from tool import laplacian, smooth


class TestLaplacianSmoothing(unittest.TestCase):
    def test_two_node_solution_and_disconnected_constant(self):
        graph = laplacian(3, [[0, 1]])
        values = np.array([0., 1., 4.])
        np.testing.assert_allclose(smooth(values, graph, 1.), [1 / 3, 2 / 3, 4.])
        np.testing.assert_array_equal(smooth(values, graph, 0.), values)

    def test_spectral_roughness_decreases_and_mean_is_preserved(self):
        graph = laplacian(9, np.column_stack((np.arange(8), np.arange(1, 9))))
        for seed in (1, 4, 7):
            values = np.random.default_rng(seed).normal(size=(9, 3))
            roughness = []
            for strength in (0., 0.1, 1., 10.):
                estimate = smooth(values, graph, strength)
                np.testing.assert_allclose(estimate.mean(0), values.mean(0), atol=1e-12)
                roughness.append(np.sum(estimate * (graph @ estimate)))
            self.assertTrue(np.all(np.diff(roughness) < 0))
