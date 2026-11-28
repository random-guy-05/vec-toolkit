import unittest

import numpy as np

import tool


class CascadeTests(unittest.TestCase):
    def test_stationary_covariance_matches_sampling(self):
        for seed, downstream_decay in enumerate((0.6, 1.2, 2.0)):
            params = dict(upstream_decay=1.2, downstream_decay=downstream_decay, coupling=0.8,
                          upstream_noise=0.7, downstream_noise=0.25)
            paths = tool.simulate(np.random.default_rng(seed), 9500, 45, 0.3, **params)
            np.testing.assert_allclose(np.cov(paths[-1], rowvar=False),
                                       tool.stationary_covariance(**params), rtol=0.055)

    def test_zero_coupling_gives_independent_variances(self):
        covariance = tool.stationary_covariance(1, 2, 0, 2, 2)
        np.testing.assert_allclose(covariance, np.diag([2, 1]))
