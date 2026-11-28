import unittest

import numpy as np

import tool


class CellCycleTests(unittest.TestCase):
    def test_module_score_cancels_cell_wide_offsets(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            expression = rng.normal(size=(35, 50))
            offset_per_cell = rng.normal(size=(35, 1))
            original = tool.module_score(expression, [1, 3, 5], 5, 3, seed)
            shifted = tool.module_score(expression + offset_per_cell, [1, 3, 5], 5, 3, seed)
            np.testing.assert_allclose(original, shifted, atol=1e-12)

    def test_regression_keeps_the_gene_mean_and_removes_linear_signal(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            covariates = rng.normal(4, 2, (2, 60))
            coefficients = rng.normal(size=(2, 4))
            expression = 10 + covariates.T @ coefficients
            corrected, estimate = tool.regress_out(expression, covariates)
            np.testing.assert_allclose(corrected, np.broadcast_to(expression.mean(0), expression.shape))
            np.testing.assert_allclose(estimate, coefficients)

    def test_phase_rule(self):
        result = tool.assign_phase(np.array([0.2, -0.1, -0.2]), np.array([0.1, 0.3, -0.1]))
        np.testing.assert_array_equal(result, ["S", "G2M", "G1"])
