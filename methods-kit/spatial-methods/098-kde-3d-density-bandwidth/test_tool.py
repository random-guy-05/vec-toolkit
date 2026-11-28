import unittest

import numpy as np

from tool import density, select_bandwidth


class TestDensity(unittest.TestCase):
    def test_single_gaussian_has_analytic_origin_and_radial_decay(self):
        h = 0.8
        expected = (2 * np.pi * h * h) ** -1.5
        np.testing.assert_allclose(density([[0., 0., 0.]], [[0., 0., 0.], [h, 0., 0.]], h),
                                   expected * np.array([1., np.exp(-0.5)]))

    def test_loo_matches_explicit_density_and_unit_scaling(self):
        for seed in (4, 7, 10):
            cells = np.random.default_rng(seed).normal(size=(18, 3))
            grid = np.array([0.2, 0.6, 1.2])
            bandwidth, obj = select_bandwidth(cells, grid)
            explicit = np.array([
                np.mean([np.log(density(np.delete(cells, i, axis=0), cells[[i]], h)[0])
                         for i in range(len(cells))]) for h in grid])
            np.testing.assert_allclose(obj, explicit)
            scaled_bandwidth, scaled_obj = select_bandwidth(cells * 3., grid * 3.)
            self.assertAlmostEqual(scaled_bandwidth, 3 * bandwidth)
            np.testing.assert_allclose(scaled_obj, obj - np.log(27))
