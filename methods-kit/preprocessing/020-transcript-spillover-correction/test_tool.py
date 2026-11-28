import unittest

import numpy as np

import tool


class SpilloverTests(unittest.TestCase):
    def test_count_simulation_conserves_each_gene(self):
        for seed in range(3):
            simulated = tool.simulate(seed, side=9)
            np.testing.assert_array_equal(simulated["T"].sum(0), simulated["O"].sum(0))
            np.testing.assert_allclose(simulated["M"].sum(axis=1), 1)
            self.assertTrue(np.all(simulated["M"] >= 0))

    def test_exact_expectation_can_be_unmixed(self):
        for seed in range(3):
            data = tool.simulate(seed, side=9)
            expected = data["M"].T @ data["T"]
            estimate, fitted = tool.estimate_rate(expected, data["W"], data["labels"], data["markers"])
            recovered = tool.unmix_nonnegative(expected, data["M"])
            np.testing.assert_allclose(recovered, data["T"], atol=1e-6)
            self.assertAlmostEqual(estimate, 0.03, delta=0.001)
            self.assertLess(np.linalg.norm(fitted - data["T"]), np.linalg.norm(expected - data["T"]))
