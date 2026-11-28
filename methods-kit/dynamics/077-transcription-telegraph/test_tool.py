import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_stationary_mean_variance_match_formula(self):
        on, off, synthesis, decay = 1.0, 3.0, 25.0, 1.3
        p = on / (on + off)
        expect = synthesis * p / decay
        variance = expect + synthesis ** 2 * p * (1 - p) / (decay * (decay + on + off))
        for seed in range(4):
            rng = np.random.default_rng(seed)
            data = tool.stationary_sample(on, off, synthesis, decay, 30000, rng)
            self.assertAlmostEqual(data.mean(), expect, delta=0.13)
            self.assertAlmostEqual(data.var(), variance, delta=1.0)
            np.testing.assert_allclose(tool.fit_promoter_rates(data, synthesis, decay), [on, off], rtol=0.13)

    def test_constant_counts_do_not_identify_positive_rates(self):
        with self.assertRaises(ValueError):
            tool.fit_promoter_rates(np.full(20, 4), 20, 1)
