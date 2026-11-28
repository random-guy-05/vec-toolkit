import unittest

import numpy as np

import tool


class FootprintTests(unittest.TestCase):
    def test_sign_and_normalization(self):
        actual = tool.footprint_scores([3, -3, 1], [[2, -2, 0], [-1, 1, 0]])
        np.testing.assert_allclose(actual, [3 * np.sqrt(2), -3 * np.sqrt(2)])

    def test_detects_planted_effect_and_conditions_on_strata(self):
        for seed in (3, 7, 22):
            rng = np.random.default_rng(seed)
            strata = np.repeat([0, 1], 20)
            weight = np.tile([1, -1], (1, 20))
            baseline = 5 * strata
            _, null = tool.permutation_pvalues(baseline, weight, strata, rng, 199)
            _, p = tool.permutation_pvalues(baseline + weight[0], weight, strata, rng, 199)
            self.assertEqual(null[0], 1.0)
            self.assertLess(p[0], 0.02)
