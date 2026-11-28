import unittest

import numpy as np

import tool


class WalkTests(unittest.TestCase):
    def test_two_connected_nodes_and_isolated_node(self):
        graph = [[0, 2, 0], [2, 0, 0], [0, 0, 0]]
        np.testing.assert_allclose(tool.walk(graph, [1, 0, 0], 0.25), [4/7, 3/7, 0])
        np.testing.assert_allclose(tool.walk(graph, [0, 0, 1]), [0, 0, 1])

    def test_matches_direct_stationary_solve(self):
        for seed in (2, 7, 15):
            rng = np.random.default_rng(seed)
            graph = rng.uniform(size=(5, 5))
            transition = graph / graph.sum(axis=1, keepdims=True)
            seed_weights = np.array([0, 0.3, 0.7, 0, 0])
            exact = np.linalg.solve(np.eye(5) - 0.7 * transition.T, 0.3 * seed_weights)
            np.testing.assert_allclose(tool.walk(graph, seed_weights), exact, atol=1e-10)
