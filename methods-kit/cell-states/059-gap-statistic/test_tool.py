import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_single_cluster_dispersion_equals_centered_square_sum(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = rng.normal(size=(24, 4))
            self.assertAlmostEqual(tool.dispersion(x, 1, rng), np.sum((x - x.mean(0)) ** 2))

    def test_separated_clusters_selected(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            centers = np.array([[0, 0], [7, 0], [4, 7]])
            x = (centers[:, None] + rng.normal(0, 0.2, (3, 16, 2))).reshape(-1, 2)
            gap, _, chosen = tool.gap_statistic(x, [1, 2, 3, 4], rng, n_reference=8)
            self.assertEqual(chosen, 3)
            self.assertGreater(gap[2], gap[1])
