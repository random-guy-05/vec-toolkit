import unittest

import numpy as np

import tool


class MixtureRegressionTests(unittest.TestCase):
    def test_recovers_both_linear_modes_and_changing_weights(self):
        for seed in (0, 7, 13):
            x, y = tool.simulate(seed, 900)
            gate, coef, variance, history = tool.fit(x, y)
            np.testing.assert_allclose(coef[0], [-2, 2], atol=0.13)
            np.testing.assert_allclose(coef[1], [0.5, -1 / 3], atol=0.16)
            np.testing.assert_allclose(variance, 0.09, atol=0.025)
            self.assertGreater(gate[1], 2)
            self.assertGreaterEqual(np.diff(history).min(), -1e-8)

    def test_posterior_uses_both_likelihood_and_mixture_weight(self):
        resp, _ = tool.posterior(
            np.ones((1, 1)), np.zeros(1), np.array([np.log(3)]), np.zeros((1, 2)), np.ones(2)
        )
        np.testing.assert_allclose(resp, [[0.25, 0.75]])
