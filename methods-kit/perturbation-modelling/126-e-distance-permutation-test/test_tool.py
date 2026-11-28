import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_126_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestEDistance(unittest.TestCase):
    def test_zero_for_identical_and_symmetric_nonnegative(self):
        rng = np.random.default_rng(0)
        X, Y = rng.normal(size=(60, 4)), rng.normal(size=(80, 4)) + 0.2
        self.assertAlmostEqual(tool.e_distance(X, X), 0.0, places=9)
        self.assertAlmostEqual(tool.e_distance(X, Y), tool.e_distance(Y, X), places=10)
        self.assertGreater(tool.e_distance(X, Y), 0)

    def test_matches_closed_form_1d(self):
        rng = np.random.default_rng(1)
        for delta, sy in [(0.5, 1.0), (1.0, 1.0), (0.0, 1.8)]:
            est = np.mean([tool.e_distance(rng.normal(0, 1, (1500, 1)), rng.normal(delta, sy, (1500, 1))) for _ in range(4)])
            self.assertAlmostEqual(est, tool.e_distance_normal_1d(delta, 1.0, sy), delta=0.02)

    def test_invariances_and_scaling(self):
        rng = np.random.default_rng(2)
        X, Y = rng.normal(size=(50, 3)), rng.normal(size=(50, 3)) + 0.5
        Q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        e0 = tool.e_distance(X, Y)
        self.assertAlmostEqual(tool.e_distance(X @ Q + 7.0, Y @ Q + 7.0), e0, places=8)
        self.assertAlmostEqual(tool.e_distance(3 * X, 3 * Y), 3 * e0, places=8)

    def test_permutation_p_is_calibrated(self):
        ps = []
        for seed in range(150):
            rng = np.random.default_rng(seed)
            ps.append(tool.e_test(rng.normal(size=(30, 3)), rng.normal(size=(30, 3)), 99, rng)[1])
        ps = np.array(ps)
        self.assertLess(np.mean(ps <= 0.05), 0.11)
        self.assertGreater(np.mean(ps <= 0.2), 0.12)
        self.assertGreaterEqual(ps.min(), 1 / 100)

    def test_power_increases_with_shift(self):
        pw = []
        for shift in (0.0, 0.4, 0.9):
            hits = 0
            for seed in range(40):
                rng = np.random.default_rng(seed)
                X, Y = rng.normal(size=(40, 3)), rng.normal(size=(40, 3)) + shift
                hits += tool.e_test(X, Y, 99, rng)[1] <= 0.05
            pw.append(hits / 40)
        self.assertLess(pw[0], 0.2)
        self.assertGreater(pw[1], pw[0])
        self.assertGreater(pw[2], 0.9)

    def test_sees_variance_change_with_equal_means(self):
        rng = np.random.default_rng(3)
        X, Y = rng.normal(size=(200, 4)), 2.0 * rng.normal(size=(200, 4))
        E, p = tool.e_test(X, Y, 199, rng)
        self.assertLess(p, 0.01)

    def test_test_statistic_matches_direct(self):
        rng = np.random.default_rng(4)
        X, Y = rng.normal(size=(25, 2)), rng.normal(size=(35, 2)) + 0.3
        self.assertAlmostEqual(tool.e_test(X, Y, 9, rng)[0], tool.e_distance(X, Y), places=9)


if __name__ == "__main__":
    unittest.main()
