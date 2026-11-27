import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

SEEDS = [0, 1, 2, 3, 7]


class TestMistakes(unittest.TestCase):
    def test_mean_collapse_keeps_mean_loses_spread(self):
        for s in SEEDS:
            d = tool.demo_mean_collapse(np.random.default_rng(s))
            self.assertAlmostEqual(d["collapsed"]["mean_error"], d["good"]["mean_error"], places=3)
            self.assertLess(d["collapsed"]["spread_ratio"], 0.95 * d["good"]["spread_ratio"])

    def test_in_sample_flatters(self):
        for s in SEEDS:
            d = tool.demo_in_sample(np.random.default_rng(s))
            self.assertEqual(d["nn_distance_vs_training_cells"], 0.0)
            self.assertGreater(d["nn_distance_vs_fresh_cells_same_stage"], 1.0)
            self.assertEqual(d["fraction_exact_training_copies"], 1.0)

    def test_sharpening_drops_rare_types(self):
        for s in SEEDS:
            d = tool.demo_rare_types(np.random.default_rng(s))
            oc, ho = d["over_confident_gamma3"], d["honest_sampling"]
            self.assertLess(oc["rare_mass_pred"], 0.2 * oc["rare_mass_truth"])
            self.assertGreater(oc["tv_distance"], 3 * ho["tv_distance"])

    def test_independent_genes_keep_marginals_break_structure(self):
        for s in SEEDS:
            d = tool.demo_independent_genes(np.random.default_rng(s))
            self.assertTrue(d["independent_genes"]["marginals_identical_to_good"])
            self.assertAlmostEqual(d["independent_genes"]["spread_ratio"], d["good"]["spread_ratio"])
            self.assertGreater(d["independent_genes"]["corr_structure_error"],
                               3 * d["good"]["corr_structure_error"])

    def test_check_closed_forms(self):
        a = np.arange(12.0).reshape(4, 3)
        self.assertAlmostEqual(tool.check_spread(a, a), 1.0)
        self.assertAlmostEqual(tool.check_mean_error(a + 2, a), 2.0)
        self.assertEqual(tool.check_memorisation(a[:2], a), 1.0)
        r = tool.check_rare_types(np.array([0, 0, 1, 1]), np.array([0, 0, 1, 1]), 2)
        self.assertEqual(r["tv_distance"], 0.0)


if __name__ == "__main__":
    unittest.main()
