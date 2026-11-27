import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestTruthEnsemble(unittest.TestCase):
    def test_skill_anchors(self):
        rng = np.random.default_rng(0)
        t, f = rng.normal(size=10), rng.normal(size=10)
        self.assertAlmostEqual(tool.skill(t, t, f), 100.0)
        self.assertAlmostEqual(tool.skill(f, t, f), 50.0)

    def test_mean_rule_permutation_invariant(self):
        for seed in range(4):
            S = np.random.default_rng(seed).normal(size=(5, 7))
            perm = np.random.default_rng(seed + 10).permutation(7)
            self.assertEqual(tool.choose(S, "mean"), tool.choose(S[:, perm], "mean"))

    def test_ensemble_choice_has_lower_regret(self):
        for seed in range(3):
            r = tool.regret_simulation(np.random.default_rng(seed), reps=200)
            self.assertLess(r["mean"], r["single"])

    def test_hedged_candidate_preferred_on_average(self):
        # the centre candidate (index 2) should win the ensemble mean most often
        wins = 0
        for seed in range(20):
            rng = np.random.default_rng(seed)
            w = tool.World(rng)
            S = tool.score_matrix(w.candidates(noise=0.0), [w.truth() for _ in range(30)], w.floor)
            wins += tool.choose(S, "mean") == 2
        self.assertGreaterEqual(wins, 15)


if __name__ == "__main__":
    unittest.main()
