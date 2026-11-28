import unittest

import numpy as np

import tool


class ResponseRatioTests(unittest.TestCase):
    def test_paired_scaling_does_not_change_the_answer(self):
        for seed in (0, 7, 23):
            ctrl, trt = np.array([1, 4, 2]), np.array([2, 4, 8])
            scale = np.array([2, 0.5, 1.2])
            a, ci_a = tool.paired_ratio(ctrl, trt, np.random.default_rng(seed))
            b, ci_b = tool.paired_ratio(ctrl * scale, trt * scale, np.random.default_rng(seed))
            self.assertAlmostEqual(a, 2)
            self.assertAlmostEqual(b, a)
            np.testing.assert_allclose(ci_a, ci_b)

    def test_constant_ratio_has_degenerate_interval(self):
        estimate, interval = tool.paired_ratio([1, 2, 4], [3, 6, 12], np.random.default_rng(7))
        self.assertAlmostEqual(estimate, 3)
        np.testing.assert_allclose(interval, [3, 3])
