import unittest

import numpy as np

import tool


class LagGainTests(unittest.TestCase):
    def test_known_lag_dominates_reverse(self):
        for seed in (0, 7, 21):
            driver, response = tool.simulate(seed)
            self.assertGreater(tool.lag_gain(driver, response), 0.75)
            self.assertLess(tool.lag_gain(response, driver), 0.04)

    def test_redundant_driver_adds_nothing(self):
        response = tool.simulate(7)[0]
        self.assertAlmostEqual(tool.lag_gain(3 * response + 2, response), 0)
