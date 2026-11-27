import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestRollingOrigin(unittest.TestCase):
    def test_closed_forms(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            a, b = rng.normal(size=5), rng.normal(size=5)
            lin = np.array([a + b * t for t in range(6)])
            np.testing.assert_allclose(tool.forecast(lin, 3, "linear"), a + b * 8)
            const = np.tile(a, (6, 1))
            np.testing.assert_allclose(tool.forecast(const, 2, "copy"), a)
            np.testing.assert_allclose(tool.forecast(lin, 2, "damped", phi=1.0), tool.forecast(lin, 2, "linear"))
            np.testing.assert_allclose(tool.forecast(lin, 2, "damped", phi=0.0), tool.forecast(lin, 2, "copy"))

    def test_no_future_leakage(self):
        rng = np.random.default_rng(0)
        data = rng.normal(size=(8, 4))
        poisoned = data.copy()
        poisoned[5:] = np.nan
        poisoned[5] = data[5]   # the evaluation stage itself is allowed
        r1 = tool.rolling_origin(data, [4], 1)
        r2 = tool.rolling_origin(poisoned, [4], 1)
        self.assertEqual(r1, r2)

    def test_window_dependent_choice(self):
        for seed in range(3):
            rows = {(r["horizon"], r["evaluated_on"]): r for r in tool.simulate(seed, reps=25)}
            self.assertEqual(rows[(1, "early_origins")]["best"], "linear")
            self.assertNotEqual(rows[(2, "unseen_target")]["best"], "linear")
            self.assertEqual(rows[(2, "late_origins")]["best"], rows[(2, "unseen_target")]["best"])


if __name__ == "__main__":
    unittest.main()
