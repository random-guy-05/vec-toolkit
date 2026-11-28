import unittest

import numpy as np

import tool


class DenoisingTests(unittest.TestCase):
    def test_linear_score_recovers_smoothed_gaussian(self):
        for seed in (1, 7, 23):
            rng = np.random.default_rng(seed)
            mean = np.array([0.5, -1.0])
            covariance = np.array([[1.2, 0.3], [0.3, 0.7]])
            x = rng.multivariate_normal(mean, covariance, 12000)
            sigma = 0.7
            mat, offset = tool.fit_linear_dsm(x, sigma, rng)
            exact = -np.linalg.inv(covariance + sigma**2 * np.eye(2))
            np.testing.assert_allclose(mat, exact, atol=0.06)
            np.testing.assert_allclose(offset, -exact @ mean, atol=0.08)

    def test_mixture_score_is_analytic_in_one_component(self):
        x = np.array([[3.0, -2.0], [1.0, 4.0]])
        mean = np.array([[1.0, -1.0]])
        np.testing.assert_allclose(
            tool.mixture_score(x, 0.5, mean, np.ones(1), np.array([0.7])),
            -(x - mean) / (0.5**2 + 0.7**2),
        )
