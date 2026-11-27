import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestDrift(unittest.TestCase):
    def test_z_matches_explicit_prediction(self):
        rng = np.random.default_rng(0)
        x = rng.uniform(0, 10, 8)
        y = 1 + x + rng.normal(0, 1, 8)
        z = tool.standardized_residuals(x, y, min_fit=7)
        X = np.column_stack([np.ones(7), x[:7]])
        c, *_ = np.linalg.lstsq(X, y[:7], rcond=None)
        self.assertEqual(np.sign(z[0]), np.sign(y[7] - (c[0] + c[1] * x[7])))

    def test_null_z_is_roughly_standard(self):
        zs = []
        for seed in range(150):
            x, y, _ = tool.make_stream(np.random.default_rng(seed), offset=0.0)
            zs.extend(tool.standardized_residuals(x, y, min_fit=6))
        zs = np.array(zs)
        self.assertLess(abs(zs.mean()), 0.1)
        self.assertAlmostEqual(zs.std(), 1.0, delta=0.2)   # t-like tails, so loose

    def test_detection_and_false_alarms(self):
        for seed in range(3):
            r = tool.simulate(seed, reps=150)
            self.assertGreater(r["detection_rate"], 0.7)
            self.assertLess(r["false_alarm_rate_no_drift"], 0.12)

    def test_family_term_helps_under_drift(self):
        for seed in range(4):
            ex = tool.simulate(seed, reps=5)["example"]
            self.assertLess(ex["loo_mae_family_term"], ex["loo_mae_pooled"])

    def test_cusum_closed_cases(self):
        self.assertEqual(tool.cusum([0.0] * 20), -1)
        self.assertEqual(tool.cusum([3.0] * 5), 2)    # 2.5, 5.0, 7.5 > 5
        self.assertEqual(tool.cusum([9.0, 0.0, 0.0]), -1)  # one wild z is clipped to 3


if __name__ == "__main__":
    unittest.main()
