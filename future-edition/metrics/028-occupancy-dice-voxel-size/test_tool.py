import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestDice(unittest.TestCase):
    def test_limits(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            x, y = tool.ellipsoid(rng, 300), tool.ellipsoid(rng, 300)
            self.assertEqual(tool.occupancy_dice(x, x, 0.1), 1.0)
            self.assertEqual(tool.occupancy_dice(x, y, 1e-6), 0.0)
            self.assertEqual(tool.occupancy_dice(x, y, 100.0, origin=[-50, -50, -50]), 1.0)
            self.assertEqual(tool.occupancy_dice(x, y, 0.2), tool.occupancy_dice(y, x, 0.2))

    def test_integer_voxel_translation_invariance(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, y = tool.ellipsoid(rng, 300), tool.ellipsoid(rng, 300)
            t = np.array([3, -2, 5]) * 0.25
            self.assertEqual(tool.occupancy_dice(x, y, 0.25), tool.occupancy_dice(x + t, y + t, 0.25))

    def test_dice_formula(self):
        a, b = {(0, 0, 0), (1, 0, 0), (2, 0, 0)}, {(1, 0, 0), (2, 0, 0)}
        self.assertAlmostEqual(tool.dice(a, b), 0.8)

    def test_best_voxel_is_interior(self):
        for seed in range(3):
            out = tool.run(seed)
            sizes = [r["voxel"] for r in out["sweep"]]
            self.assertNotIn(out["most_discriminating_voxel"], (sizes[0], sizes[-1]))
            ds = [r["dice_same_shape"] for r in out["sweep"]]
            self.assertLess(ds[0], ds[-2])
            self.assertTrue(any(r["origin_range_same_shape"] > 0.005 for r in out["sweep"]))


if __name__ == "__main__":
    unittest.main()
