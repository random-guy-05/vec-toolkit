import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestD2(unittest.TestCase):
    def test_rigid_and_mirror_invariance(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            x = tool.ellipsoid(rng, 200)
            R = tool.random_rotation(rng)
            y = x @ R.T + rng.normal(size=3)
            np.testing.assert_allclose(tool.pair_distances(x), tool.pair_distances(y), atol=1e-9)
            self.assertLess(tool.d2_distance(x, y), 0.01)
            self.assertEqual(tool.d2_distance(x, x * np.array([1, -1, 1.0])), 0.0)

    def test_normalisation_removes_scale(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = tool.ellipsoid(rng, 200)
            self.assertLess(tool.d2_distance(x, 1.4 * x), 0.01)
            self.assertGreater(tool.d2_distance(x, 1.4 * x, normalise=False, rmax=6.0), 0.1)

    def test_homometric_sets_share_d2(self):
        a, b = tool.on_line(tool.HOMOMETRIC_A), tool.on_line(tool.HOMOMETRIC_B)
        np.testing.assert_array_equal(np.sort(tool.pair_distances(a)), np.sort(tool.pair_distances(b)))
        mirrored = np.sort(17 - tool.HOMOMETRIC_A)
        self.assertFalse(np.array_equal(mirrored, tool.HOMOMETRIC_B))  # not a mirror copy either

    def test_floor_shrinks_with_n_and_elongation_detected(self):
        for seed in range(3):
            out = tool.run(seed)
            f = out["replicate_floor_by_n"]
            self.assertGreater(f["100"], f["500"])
            self.assertGreater(out["elongated_long_axis_2.0_to_2.6"], 2 * f["500"])


if __name__ == "__main__":
    unittest.main()
