import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestOptimism(unittest.TestCase):
    def test_naive_bias_matches_formula(self):
        for seed in range(3):
            for row in tool.simulate(seed, ns=(5, 20), reps=3000):
                self.assertAlmostEqual(row["bias_naive"], row["formula_naive_bias"], delta=0.08)

    def test_bias_grows_with_n(self):
        rows = tool.simulate(0, ns=(2, 10, 40), reps=2000)
        b = [r["bias_naive"] for r in rows]
        self.assertTrue(b[0] < b[1] < b[2])

    def test_corrections(self):
        for seed in range(3):
            for row in tool.simulate(seed, ns=(10,), reps=3000):
                self.assertLess(abs(row["bias_eb_shrunk"]), 0.35 * row["bias_naive"])
                self.assertLess(abs(row["bias_independent_proxy"]), 0.07)

    def test_expected_max_known_values(self):
        self.assertAlmostEqual(tool.expected_max_std_normal(2), 1 / np.sqrt(np.pi), delta=0.01)
        self.assertEqual(tool.expected_max_std_normal(1), 0.0)

    def test_shrink_no_noise_is_identity(self):
        x = np.array([1.0, 2.0, 4.0])
        np.testing.assert_allclose(tool.eb_shrink(x, 0.0), x)


if __name__ == "__main__":
    unittest.main()
