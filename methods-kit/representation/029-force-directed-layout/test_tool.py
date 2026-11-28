import unittest

import numpy as np

import tool


class LayoutTests(unittest.TestCase):
    def test_force_matches_energy_gradient_and_balances(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            adjacency = tool.cycle(9)
            positions = rng.normal(size=(9, 2))
            force = tool.forces(positions, adjacency, 0.9)
            np.testing.assert_allclose(force.sum(0), 0, atol=1e-12)
            for index in ((0, 0), (3, 1), (7, 0)):
                step = np.zeros_like(positions)
                step[index] = 1e-6
                difference = tool.energy(positions - step, adjacency, 0.9) - tool.energy(positions + step, adjacency, 0.9)
                self.assertAlmostEqual(force[index], difference / (2e-6), places=7)
            _, history = tool.layout(adjacency, 100, seed, history_at=(0, 100))
            self.assertLess(history[100], history[0])

    def test_cycle_shortest_paths_and_tied_ranks(self):
        n = 14
        direct = abs(np.arange(n)[:, None] - np.arange(n)[None, :])
        np.testing.assert_array_equal(tool.hop_distances(tool.cycle(n)), np.minimum(direct, n - direct))
        self.assertAlmostEqual(tool.spearman([2, 2, 1, 0], [0, 0, 1, 2]), -1.0)

    def test_many_paths_do_not_overflow(self):
        adjacency = np.zeros((258, 258), dtype=bool)
        adjacency[:2, 2:] = True
        adjacency[2:, :2] = True
        self.assertEqual(tool.hop_distances(adjacency)[0, 1], 2)
