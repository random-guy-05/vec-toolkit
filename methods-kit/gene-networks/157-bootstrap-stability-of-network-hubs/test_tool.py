import unittest

import numpy as np

import tool


class HubTests(unittest.TestCase):
    def test_star_has_known_centrality(self):
        graph = np.zeros((5, 5))
        graph[0, 1:] = graph[1:, 0] = 1
        degree, eigen = tool.centralities(graph)
        np.testing.assert_array_equal(degree, [4, 1, 1, 1, 1])
        np.testing.assert_allclose(eigen, np.array([1, 0.5, 0.5, 0.5, 0.5]) / np.sqrt(2))

    def test_planted_hub_is_stable(self):
        for seed in (1, 7, 16):
            frequencies = tool.hub_frequency(tool.simulate(seed), 0.48, 1, 120, np.random.default_rng(seed))
            self.assertGreater(frequencies[0], 0.96)
            self.assertAlmostEqual(frequencies.sum(), 1)
