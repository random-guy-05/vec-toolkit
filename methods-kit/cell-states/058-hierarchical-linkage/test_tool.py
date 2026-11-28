import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_linkage_matches_pairwise_distances_of_merged_leaves(self):
        for seed in range(3):
            features = np.random.default_rng(seed).normal(size=(15, 3))
            for name, reduce in [("single", np.min), ("complete", np.max), ("average", np.mean)]:
                tree = tool.linkage(features, name)
                leaves = {i: [i] for i in range(len(features))}
                for step, (a, b, height, size) in enumerate(tree):
                    left, right = leaves[int(a)], leaves[int(b)]
                    reference = np.linalg.norm(features[left, None] - features[None, right], axis=2)
                    self.assertAlmostEqual(height, reduce(reference))
                    self.assertEqual(size, len(left) + len(right))
                    leaves[len(features) + step] = left + right
                self.assertTrue(np.all(np.diff(tree[:, 2]) >= -1e-10))

    def test_cut_recovers_two_distant_groups(self):
        rng = np.random.default_rng(0)
        x = np.r_[rng.normal(0, 0.1, 10), rng.normal(10, 0.1, 10)]
        for name in ("single", "complete", "average"):
            labels = tool.cut(tool.linkage(x[:, None], name), 2)
            np.testing.assert_array_equal(labels == labels[0], np.arange(20) < 10)
