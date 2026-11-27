import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestEnergy(unittest.TestCase):
    def test_identity_with_distance_kernel_any_anchor(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            x, y = rng.normal(size=(60, 3)), rng.normal(size=(45, 3)) + 0.7
            z0 = rng.normal(size=3) * 5
            self.assertAlmostEqual(tool.energy_distance(x, y), tool.mmd2_v(x, y, tool.distance_kernel(z0)), places=9)

    def test_homogeneous_degree_one(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, y = rng.normal(size=(50, 4)), rng.normal(size=(50, 4)) * 1.5
            self.assertAlmostEqual(tool.energy_distance(3 * x, 3 * y), 3 * tool.energy_distance(x, y), places=9)

    def test_energy_keeps_growing_gaussian_saturates(self):
        for seed in range(3):
            fi = tool.run(seed)["far_increment"]
            self.assertGreater(fi["energy_32_minus_16"], 28.0)
            self.assertLess(fi["energy_32_minus_16"], 34.0)
            self.assertLess(abs(fi["gauss_32_minus_16"]), 5e-3)

    def test_v_statistic_nonnegative_unbiased_can_be_below(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, y = rng.normal(size=(40, 2)), rng.normal(size=(40, 2))
            self.assertGreaterEqual(tool.energy_distance(x, y), 0.0)
            self.assertLess(tool.energy_distance(x, y, unbiased=True), tool.energy_distance(x, y))


if __name__ == "__main__":
    unittest.main()
