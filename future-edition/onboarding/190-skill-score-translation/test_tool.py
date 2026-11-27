import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestSkill(unittest.TestCase):
    def test_anchors_and_roundtrip(self):
        rng = np.random.default_rng(0)
        for _ in range(50):
            fl, ce = rng.uniform(-5, 5, 2)
            if abs(fl - ce) < 1e-3:
                continue
            self.assertAlmostEqual(float(tool.skill(fl, fl, ce)), 50.0)
            self.assertAlmostEqual(float(tool.skill(ce, fl, ce)), 100.0)
            s = rng.uniform(0, 120)
            self.assertAlmostEqual(float(tool.skill(tool.raw_from_skill(s, fl, ce), fl, ce)), s)

    def test_linearity_and_per_point(self):
        fl, ce = 0.8, 0.2
        a, b = tool.raw_from_skill(70, fl, ce), tool.raw_from_skill(71, fl, ce)
        self.assertAlmostEqual(float(b - a), tool.raw_per_point(fl, ce))
        self.assertAlmostEqual(float(tool.raw_from_skill(75, fl, ce)), 0.5)

    def test_direction_handled(self):
        self.assertGreater(float(tool.skill(0.3, 0.8, 0.2)), 50)   # lower better
        self.assertGreater(float(tool.skill(0.7, 0.4, 0.9)), 50)   # higher better

    def test_unbiased_large_prediction_often_beats_split_half(self):
        for s in range(4):
            r = tool.run(s)
            self.assertGreaterEqual(r["toy_above_ceiling_fraction_over_100_in_20_draws"], 0.6)

    def test_deterministic(self):
        self.assertEqual(tool.run(5), tool.run(5))


if __name__ == "__main__":
    unittest.main()
