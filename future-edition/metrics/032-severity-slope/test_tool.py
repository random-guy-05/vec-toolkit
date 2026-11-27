import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestSeverity(unittest.TestCase):
    def test_exact_scaling(self):
        for seed in range(4):
            d = tool.simulate(np.random.default_rng(seed))
            for c in (0.3, 1.0, 2.5, -1.0):
                self.assertAlmostEqual(tool.severity_slope(c * d, d), c, places=12)
        self.assertIsNone(tool.severity_slope(np.ones(3), np.zeros(3)))

    def test_dilution_and_selection(self):
        for seed in range(4):
            m = tool.run(seed)["mean_slope"]
            self.assertAlmostEqual(m["pred_noise_0.3_exact_truth"], 1.0, delta=0.05)
            self.assertAlmostEqual(m["perfect_pred_truth_noise_0.15"], m["expected_dilution_formula"], delta=0.03)
            self.assertLess(m["perfect_pred_truth_noise_0.15"], 0.9)
            self.assertLess(m["perfect_pred_on_truth_selected_|dt|>=0.25"], 0.97)
            self.assertLess(m["reverse_regression_truth_on_pred_noise_0.3"], 0.8)


if __name__ == "__main__":
    unittest.main()
