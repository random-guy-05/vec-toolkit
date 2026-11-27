import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestAnchorSelection(unittest.TestCase):
    def test_hat_trace_equals_parameters(self):
        for seed in range(4):
            P, _ = tool.make_pool(np.random.default_rng(seed), 10)
            F = tool.features(P)
            self.assertAlmostEqual(tool.leverage(F, F).sum(), 3.0, places=8)

    def test_greedy_beats_habit_and_random(self):
        for seed in range(4):
            r = tool.simulate(seed, reps=50)
            c = r["avg_target_pred_var_over_sigma2"]
            self.assertLessEqual(c["greedy_i_optimal"], c["top_k_by_proxy"])
            self.assertLessEqual(c["greedy_i_optimal"], c["random_median"])
            self.assertLess(r["simulated_target_rmse"]["greedy_i_optimal"], r["simulated_target_rmse"]["top_k_by_proxy"])

    def test_far_candidate_flagged(self):
        for seed in range(3):
            r = tool.simulate(seed, reps=5)
            self.assertTrue(r["far_candidate_check_greedy"][0]["extrapolation"])

    def test_1d_extremes(self):
        # one proxy, targets spread: greedy picks the two ends first (D/I-optimal for a line)
        x = np.linspace(0, 1, 11)
        F = tool.features(x[:, None])
        sel = tool.greedy_i_optimal(F, F, 2)
        self.assertEqual(sorted(sel), [0, 10])


if __name__ == "__main__":
    unittest.main()
