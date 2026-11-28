import unittest

import numpy as np

from tool import grid_edges, smooth_labels


class TestPotts(unittest.TestCase):
    def test_zero_penalty_is_independent(self):
        rng = np.random.default_rng(3)
        cost = rng.random((12, 3))
        labels, _ = smooth_labels(cost, grid_edges((3, 4)), 0)
        np.testing.assert_array_equal(labels, cost.argmin(1))

    def test_isolated_mislabel_flips(self):
        cost = np.tile([0., 5.], (9, 1))
        cost[4] = [0.5, 0.]
        labels, history = smooth_labels(cost, grid_edges((3, 3)), 1.)
        np.testing.assert_array_equal(labels, 0)
        self.assertLess(history[-1], history[0])

    def test_objective_decreases_at_every_sweep(self):
        for seed in (2, 7, 17):
            cost = np.random.default_rng(seed).random((30, 3))
            _, history = smooth_labels(cost, grid_edges((5, 6)), 0.4)
            self.assertTrue(np.all(np.diff(history) <= 1e-12))
