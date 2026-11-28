import unittest

import numpy as np

import tool


class VarianceComponentsTests(unittest.TestCase):
    def test_balanced_anova_by_hand(self):
        mean, within, between = tool.variance_components([[0, 2], [4, 6]])
        self.assertEqual((mean, within, between), (3, 2, 7))

    def test_recovers_components_and_shared_offsets(self):
        for seed in (1, 7, 21):
            x = tool.sample(np.random.default_rng(seed), 5000, 12, 4, 2, 3)
            np.testing.assert_allclose(tool.variance_components(x), [4, 2, 3], atol=0.18)
            self.assertGreater(np.corrcoef(x[:, 0], x[:, 1])[0, 1], 0.54)
