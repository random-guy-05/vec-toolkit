import unittest

import numpy as np

import tool


class PCSkeletonTests(unittest.TestCase):
    def test_chain_and_collider_have_same_skeleton_different_separators(self):
        for seed in (2, 7, 15):
            for collider in (False, True):
                graph, removed = tool.skeleton(tool.simulate(seed, collider))
                np.testing.assert_array_equal(graph, [[0, 1, 0], [1, 0, 1], [0, 1, 0]])
                self.assertEqual(removed[(0, 2)], () if collider else (1,))
