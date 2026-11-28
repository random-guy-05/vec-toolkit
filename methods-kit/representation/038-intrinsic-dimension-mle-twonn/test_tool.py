import unittest

import numpy as np

import tool


class IntrinsicDimensionTests(unittest.TestCase):
    def test_neighbor_estimate_recovers_low_dimensional_gaussian(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            data = tool.random_embedding(rng, rng.normal(size=(650, 3)), 14)
            estimate, _ = tool.mle_dimension(data, k=10)
            scaled, _ = tool.mle_dimension(8 * data + 200, k=10)
            self.assertAlmostEqual(estimate, scaled, places=8)
            self.assertAlmostEqual(estimate, 3, delta=0.35)

    def test_twonn_pareto_model_and_no_trimming(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            ratios = np.exp(rng.exponential(0.25, 8000))
            mle, fitted = tool.twonn_dimension(mu=ratios, discard=0)
            self.assertAlmostEqual(mle, 4.0, delta=0.18)
            self.assertAlmostEqual(fitted, 4.0, delta=0.24)

    def test_coincident_points_report_undefined_ratio(self):
        with self.assertRaises(ValueError):
            tool.twonn_dimension(np.array([[0, 0], [0, 0], [1, 1], [3, 3]]))
