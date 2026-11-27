import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestSW(unittest.TestCase):
    def test_translation_closed_form(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            dirs = tool.random_directions(rng, 4000)
            x = tool.ellipsoid(rng, 200)
            t = rng.normal(size=3)
            got = tool.sliced_wasserstein(x, x + t, dirs)
            self.assertAlmostEqual(got, np.sqrt(np.mean((dirs @ t) ** 2)), places=9)
            self.assertAlmostEqual(got, np.linalg.norm(t) / np.sqrt(3), delta=0.03 * np.linalg.norm(t))

    def test_metric_basics_and_homogeneity(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            dirs = tool.random_directions(rng)
            x, y = tool.ellipsoid(rng, 150), tool.ellipsoid(rng, 150) + 0.2
            self.assertEqual(tool.sliced_wasserstein(x, x, dirs), 0.0)
            self.assertAlmostEqual(tool.sliced_wasserstein(x, y, dirs), tool.sliced_wasserstein(y, x, dirs), places=12)
            self.assertAlmostEqual(tool.sliced_wasserstein(2 * x, 2 * y, dirs), 2 * tool.sliced_wasserstein(x, y, dirs), places=10)

    def test_orientation_sensitivity(self):
        for seed in range(3):
            out = tool.run(seed)
            r = out["rotation_elongated_cloud"]
            self.assertEqual(r["0deg"], 0.0)
            self.assertLess(r["10deg"], r["30deg"])
            self.assertLess(r["30deg"], r["90deg"])
            self.assertGreater(r["90deg"], 2.5 * out["replicate_noise_floor"])
            self.assertLess(out["rotation_isotropic_cloud"]["90deg"], 2 * out["replicate_noise_floor"])


if __name__ == "__main__":
    unittest.main()
