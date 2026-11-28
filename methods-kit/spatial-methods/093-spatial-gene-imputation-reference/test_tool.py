import unittest

import numpy as np

from tool import impute


class TestImputation(unittest.TestCase):
    def test_exact_queries_with_one_neighbor(self):
        panel = np.array([[0., 0.], [0., 2.], [3., 0.]])
        target = np.array([[1., -1.], [3., -2.], [5., -3.]])
        np.testing.assert_allclose(impute(panel, target, panel[[2, 0]], 1), target[[2, 0]])

    def test_convex_interpolation_and_feature_scale_invariance(self):
        for seed in (1, 4, 7):
            rng = np.random.default_rng(seed)
            panel = rng.normal(size=(50, 3))
            target = rng.normal(size=(50, 2))
            query = rng.normal(size=(20, 3))
            first = impute(panel, target, query)
            scale = np.array([50., 0.1, 2.])
            np.testing.assert_allclose(first, impute(panel * scale, target, query * scale))
            self.assertTrue(np.all(first >= target.min(0)))
            self.assertTrue(np.all(first <= target.max(0)))
