import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


def rot(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    return q * np.sign(np.diag(r))


class TestScale(unittest.TestCase):
    def test_equivariance_and_rigid_invariance(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = tool.ball(rng, 300) * np.array([2.0, 1.0, 0.7])
            for name, f in tool.ESTIMATORS.items():
                self.assertAlmostEqual(f(1.7 * x), 1.7 * f(x), places=9, msg=name)
                self.assertAlmostEqual(tool.scale_log_ratio(1.2 * x, x, f), np.log(1.2), places=9)
            self.assertAlmostEqual(tool.rms_radius(x @ rot(rng).T + 3), tool.rms_radius(x), places=9)
            self.assertAlmostEqual(tool.median_pair_distance(x @ rot(rng).T + 3), tool.median_pair_distance(x), places=9)

    def test_outlier_sensitivity(self):
        for seed in range(4):
            out = tool.run(seed)
            o = out["scale_log_ratio"]["outliers_1pct_at_5R"]
            r = out["scale_log_ratio"]["replicate"]  # outliers replace 1% of the replicate's cells
            moved = {e: abs(o[e] - r[e]) for e in o}
            self.assertGreater(moved["rms_radius"], 5 * moved["median_radius"])
            self.assertGreater(moved["rms_radius"], 5 * moved["trimmed_rms_95"])
            self.assertAlmostEqual(o["rms_radius"], out["rms_outlier_approx_1pct"], delta=0.03)
            h = out["scale_log_ratio"]["hollow_shell_same_rms"]
            self.assertLess(h["rms_radius"], 0.03)
            self.assertGreater(h["median_pair_distance"], 0.03)


if __name__ == "__main__":
    unittest.main()
