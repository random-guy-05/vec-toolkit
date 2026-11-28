import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_means_and_sizes(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            labels = rng.integers(0, 8, size=50)
            values = rng.normal(size=(50, 3))
            means, codes, counts = tool.aggregate(values, labels)
            for i, group in enumerate(np.unique(labels)):
                np.testing.assert_allclose(means[i], values[labels == group].mean(axis=0))
            np.testing.assert_array_equal(counts[codes], [sum(labels == label) for label in labels])

    def test_group_averaging_removes_noise_and_blurs_boundaries(self):
        for seed in range(4):
            result = tool.run_demo(seed)["by_group_size"]
            self.assertLess(result[20]["noise_mse"], result[1]["noise_mse"] / 8)
            self.assertGreater(result[60]["within_group_signal_mse"], result[5]["within_group_signal_mse"])
