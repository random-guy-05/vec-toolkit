import unittest

import numpy as np

import tool


class MetaAnalysisTests(unittest.TestCase):
    def test_common_effect_and_random_effects_coincide_without_heterogeneity(self):
        result = tool.pool([2, 2, 2], [1, 2, 3])
        self.assertEqual(result["tau_squared"], 0.0)
        self.assertAlmostEqual(result["common_effect"], 2)
        self.assertAlmostEqual(result["random_effects_mean"], 2)
        self.assertAlmostEqual(result["random_se"], 1 / np.sqrt(1 + 1/2 + 1/3))

    def test_equal_variance_formula_and_translation(self):
        for seed in (0, 7, 13):
            effects = np.random.default_rng(seed).normal(0, 2, 12)
            result = tool.pool(effects, np.full(12, 0.2))
            self.assertAlmostEqual(result["tau_squared"], max(0, effects.var(ddof=1) - 0.2))
            self.assertAlmostEqual(result["random_effects_mean"], effects.mean())
            shifted = tool.pool(effects + 6, np.full(12, 0.2))
            self.assertAlmostEqual(shifted["random_effects_mean"] - result["random_effects_mean"], 6)
            self.assertAlmostEqual(shifted["tau_squared"], result["tau_squared"])
