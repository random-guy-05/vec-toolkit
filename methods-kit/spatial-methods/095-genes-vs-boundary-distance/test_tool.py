import unittest

import numpy as np

from tool import boundary_trend, distance_to_boundary


class TestBoundaryTrend(unittest.TestCase):
    def test_finite_segments(self):
        boundary = [[0., 0.], [3., 0.], [3., 4.]]
        points = [[1., 1.], [4., 2.], [6., 8.], [-2., 0.]]
        np.testing.assert_allclose(distance_to_boundary(points, boundary), [1., 1., 5., 2.])

    def test_group_offsets_do_not_change_slope_or_permutation(self):
        for seed in (3, 7, 11):
            rng = np.random.default_rng(seed)
            x = rng.uniform(0, 1, 90)
            group = np.repeat(np.arange(3), 30)
            y = (1.5 * x)[:, None]
            slope, p = boundary_trend(x, y + (30 * group)[:, None], group, 99, rng)
            np.testing.assert_allclose(slope, 1.5)
            self.assertAlmostEqual(p[0], 0.01)
