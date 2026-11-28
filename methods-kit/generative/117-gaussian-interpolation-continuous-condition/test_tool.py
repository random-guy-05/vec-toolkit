import unittest

import numpy as np

import tool


class InterpolationTests(unittest.TestCase):
    def test_endpoints_and_positive_definiteness(self):
        for seed in (0, 7, 15):
            rng = np.random.default_rng(seed)
            a, b = rng.normal(size=(2, 3, 3))
            cov0, cov1 = a @ a.T + np.eye(3), b @ b.T + np.eye(3)
            v0, v1 = rng.normal(size=(2, 3))
            for t, expected in ((0, (v0, cov0)), (1, (v1, cov1))):
                actual = tool.interpolate(v0, cov0, v1, cov1, t)
                np.testing.assert_allclose(actual[0], expected[0], atol=1e-10)
                np.testing.assert_allclose(actual[1], expected[1], atol=1e-10)
            self.assertTrue(np.all(np.linalg.eigvalsh(tool.interpolate(v0, cov0, v1, cov1, 0.5)[1]) > 0))

    def test_standard_deviation_interpolates_in_one_dimension(self):
        mean, cov = tool.interpolate([0], [[1]], [4], [[9]], 0.5)
        np.testing.assert_allclose(mean, [2])
        np.testing.assert_allclose(cov, [[4]])
