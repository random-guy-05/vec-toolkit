import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestDirection(unittest.TestCase):
    def test_scale_invariance_and_negation(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            dt, de = tool.simulate_truth(rng)
            dp = dt + rng.normal(0, 0.5, len(dt))
            s = tool.direction_score(dp, dt, de)
            self.assertEqual(s, tool.direction_score(7.3 * dp, dt, de))
            self.assertAlmostEqual(tool.direction_score(-dp, dt, de), 1 - s)

    def test_zero_conventions(self):
        rng = np.random.default_rng(0)
        dt, de = tool.simulate_truth(rng)
        z = np.zeros_like(dt)
        self.assertEqual(tool.direction_score(z, dt, de, "wrong"), 0.0)
        self.assertEqual(tool.direction_score(z, dt, de, "half"), 0.5)
        self.assertIsNone(tool.direction_score(z, dt, de, "exclude"))
        self.assertEqual(tool.direction_score(dt, dt, de, "wrong"), 1.0)

    def test_half_zero_prediction(self):
        for seed in range(3):
            t = tool.run(seed)["scores_by_zero_convention"]["half_genes_left_at_zero"]
            self.assertAlmostEqual(t["wrong"], 0.5)
            self.assertAlmostEqual(t["half"], 0.75)
            self.assertAlmostEqual(t["exclude"], 1.0)

    def test_expected_matches_simulation(self):
        for seed in range(3):
            f = tool.run(seed)["finite_cell_estimate"]
            self.assertAlmostEqual(f["expected_Phi"], f["simulated_mean_200"], delta=0.01)


if __name__ == "__main__":
    unittest.main()
