import itertools
import unittest

import numpy as np

from tool import bin_means, grid_ids


class TestBinning(unittest.TestCase):
    def test_hex_assignment_matches_nearest_lattice_center(self):
        radius = np.sqrt(2 / (3 * np.sqrt(3)))
        ids = np.array(list(itertools.product(range(-10, 11), repeat=2)))
        centers = radius * np.column_stack((np.sqrt(3) * (ids[:, 0] + ids[:, 1] / 2), 1.5 * ids[:, 1]))
        for seed in (1, 4, 7):
            points = np.random.default_rng(seed).uniform(-3, 3, (100, 2))
            nearest = np.sum((points[:, None, :] - centers) ** 2, axis=2).argmin(1)
            np.testing.assert_array_equal(grid_ids(points, 1., "hex"), ids[nearest])

    def test_aggregation_preserves_grand_mean_with_cell_counts(self):
        points = np.array([[0., 1.2], [0.1, 1.4], [1.1, 1.1]])
        values = np.array([3., 5., 20.])
        ids, counts, means = bin_means(values, grid_ids(points, 1., "square"))
        np.testing.assert_array_equal(ids, [[0, 1], [1, 1]])
        np.testing.assert_array_equal(counts, [2, 1])
        np.testing.assert_array_equal(means, [4., 20.])
        self.assertAlmostEqual(np.average(means, weights=counts), values.mean())
