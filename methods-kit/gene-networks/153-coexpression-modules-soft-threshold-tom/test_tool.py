import unittest

import numpy as np

import tool


class ModuleTests(unittest.TestCase):
    def test_overlap_rewards_a_shared_neighbour(self):
        a = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=float)
        overlap = tool.topological_overlap(a)
        np.testing.assert_allclose(overlap, [[1, 1, 0.5], [1, 1, 1], [0.5, 1, 1]])
        np.testing.assert_allclose(tool.soft_adjacency(np.eye(2), 2), np.zeros((2, 2)))

    def test_recovers_planted_modules(self):
        for seed in (1, 7, 15):
            x, truth, _, _ = tool.simulate(np.random.default_rng(seed))
            result = tool.find_modules(x, beta=2)
            self.assertEqual(result["labels"].max(), 4)
            self.assertGreater(tool.adjusted_rand_index(result["labels"], truth), 0.92)
