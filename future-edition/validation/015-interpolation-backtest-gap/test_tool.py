import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestInterpBacktest(unittest.TestCase):
    def test_linear_exact_on_lines(self):
        f = lambda t: 3 - 2 * t
        self.assertAlmostEqual(tool.linear_mid(f(0.5), f(1.5)), f(1.0))

    def test_cubic_exact_on_cubics(self):
        for seed in range(4):
            c = np.random.default_rng(seed).normal(size=4)
            f = lambda t: c[0] + c[1] * t + c[2] * t ** 2 + c[3] * t ** 3
            t, h = 1.3, 0.4
            self.assertAlmostEqual(tool.cubic_mid(f(t - 3 * h), f(t - h), f(t + h), f(t + 3 * h)), f(t), places=10)

    def test_linear_error_scales_h_squared(self):
        f = np.sin
        e1 = abs(tool.linear_mid(f(1 - 0.02), f(1 + 0.02)) - f(1))
        e2 = abs(tool.linear_mid(f(1 - 0.01), f(1 + 0.01)) - f(1))
        self.assertAlmostEqual(e1 / e2, 4.0, delta=0.01)

    def test_target_never_observed(self):
        s = tool.Series(np.random.default_rng(0))
        self.assertIsNone(s.get(s.target))
        self.assertIsNone(tool.predict(s, s.target + 0.5, 0.5, "linear"))   # stencil hits target

    def test_matched_gap_agrees_more_than_small_gap(self):
        for seed in range(2):
            r = tool.simulate(seed, reps=20)
            small, matched = r["backtest"][0], r["backtest"][-1]
            self.assertGreater(matched["picks_same_method_as_target"], small["picks_same_method_as_target"])


if __name__ == "__main__":
    unittest.main()
