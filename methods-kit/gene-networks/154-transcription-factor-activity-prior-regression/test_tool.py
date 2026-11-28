import unittest

import numpy as np

import tool


class ActivityTests(unittest.TestCase):
    def test_orthogonal_prior_has_closed_form(self):
        result = tool.activity([[2, 4, 8]], [[1, 0], [0, 2], [0, 0]], penalty=2)
        np.testing.assert_allclose(result, [[2/3, 8/6]])

    def test_recovers_shared_footprints(self):
        for seed in (3, 7, 14):
            expr, prior, latent = tool.simulate(seed)
            estimated = tool.activity(expr, prior)
            self.assertLess(np.sqrt(np.mean((estimated - latent)**2)), 0.15)
