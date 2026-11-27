import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestSlotPolicy(unittest.TestCase):
    def test_ei_closed_form_vs_monte_carlo(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            mu, sd, b = rng.uniform(65, 75), rng.uniform(0.5, 3), 70.0
            mc = np.mean(np.maximum(mu + sd * rng.standard_normal(400000) - b, 0))
            self.assertAlmostEqual(tool.expected_improvement(mu, sd, b), mc, delta=0.01)

    def test_unlimited_slots_equals_submit_all(self):
        sp = tool.SlotProblem(T=4, Q=4, nodes=20, grid=301)
        rng = np.random.default_rng(0)
        X = sp.m + sp.tau * rng.standard_normal((200000, 4))
        ref = np.mean(np.maximum(sp.b0, X.max(1)))
        self.assertAlmostEqual(sp.value(0, 4, sp.b0), ref, delta=0.03)

    def test_zero_slots_value_is_current_best(self):
        sp = tool.SlotProblem(T=3, Q=1, nodes=10, grid=101)
        self.assertAlmostEqual(sp.value(0, 0, 71.0), 71.0, places=9)

    def test_dp_not_worse_than_heuristics(self):
        for seed in range(2):
            sp = tool.SlotProblem(T=6, Q=2, nodes=16, grid=201)
            vals = {p: sp.simulate(np.random.default_rng(seed), p, reps=1500)
                    for p in ("dp", "greedy", "save_for_last", "first_q")}
            for p in ("greedy", "save_for_last", "first_q"):
                self.assertGreaterEqual(vals["dp"], vals[p] - 0.05)

    def test_threshold_falls_as_deadline_nears(self):
        sp = tool.SlotProblem(T=6, Q=1, nodes=16, grid=201, drift=0.0)
        th = [sp.threshold(t, 1, 70.0) for t in range(6)]
        self.assertEqual(th[-1], "always")          # last round: a spare slot is free
        nums = [v for v in th if isinstance(v, float)]
        self.assertTrue(all(a >= b for a, b in zip(nums, nums[1:])))


if __name__ == "__main__":
    unittest.main()
