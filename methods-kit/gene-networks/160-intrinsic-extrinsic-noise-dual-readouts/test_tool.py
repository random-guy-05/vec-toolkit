import unittest

import numpy as np

import tool


class DualReadoutTests(unittest.TestCase):
    def test_exact_variance_decomposition_and_scale_invariance(self):
        original = tool.components([1, 2, 4, 5], [1, 3, 2, 4])
        self.assertAlmostEqual(original[0] + original[1], original[2])
        np.testing.assert_allclose(original, tool.components([2, 4, 8, 10], [3, 9, 6, 12]))

    def test_recovers_independent_and_shared_variance(self):
        for seed in (0, 7, 23):
            observations = tool.simulate(np.random.default_rng(seed), 12000, 2, 1)
            np.testing.assert_allclose(tool.components(*observations), [0.01, 0.04, 0.05], atol=0.002)
