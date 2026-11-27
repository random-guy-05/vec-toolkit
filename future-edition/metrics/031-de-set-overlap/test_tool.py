import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestOverlap(unittest.TestCase):
    def test_f1_jaccard_identity(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            a = set(rng.choice(100, 20, replace=False).tolist())
            b = set(rng.choice(100, 30, replace=False).tolist())
            o = tool.overlap(a, b)
            self.assertAlmostEqual(o["f1"], 2 * o["jaccard"] / (1 + o["jaccard"]), places=12)
        self.assertEqual(tool.overlap(a, a)["jaccard"], 1.0)

    def test_chance_formula(self):
        rng = np.random.default_rng(0)
        b = set(range(40))
        sims = [tool.overlap(set(rng.choice(500, 40, replace=False).tolist()), b)["jaccard"] for _ in range(3000)]
        self.assertAlmostEqual(np.mean(sims), tool.chance_jaccard(40, 40, 500), delta=0.004)

    def test_behaviour(self):
        for seed in range(4):
            out = tool.run(seed)
            o = out["mean_overlap_vs_truth_set_over_draws"]
            rep, inf, shr = o["perfect_model_replicate"], o["effects_inflated_x1.3"], o["effects_shrunk_x0.7"]
            self.assertLess(rep["jaccard"], 0.97)
            self.assertGreaterEqual(inf["recall"], rep["recall"])
            self.assertLessEqual(inf["precision"], rep["precision"])
            self.assertGreaterEqual(shr["precision"], rep["precision"])
            self.assertLess(shr["recall"], rep["recall"])
            f = out["threshold_flips"]
            self.assertGreaterEqual(f["of_which_true_effect_within_0.1_of_threshold"], 0.8 * f["genes_with_0.1<P(in set)<0.9"])


if __name__ == "__main__":
    unittest.main()
