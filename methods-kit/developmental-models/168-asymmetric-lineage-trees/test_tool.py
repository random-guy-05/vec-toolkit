import unittest

import numpy as np

import tool


class LineageTests(unittest.TestCase):
    def test_explicit_trees_have_expected_leaves(self):
        for seed in range(3):
            generator = np.random.default_rng(seed)
            stem = tool.stem_tree(generator, 0, 1, 0, seed + 4)
            expected = {"D": seed + 4, "S": 1}
            self.assertEqual(tool.leaf_counts(stem), expected)
            exported = tool.newick(stem)
            self.assertTrue(exported.endswith(";"))
            self.assertEqual(tool.leaf_counts_from_newick(exported), expected)
            timer = tool.timer_tree(seed + 3)
            self.assertEqual(tool.leaf_counts(timer), {"T": 2 ** (seed + 3)})

    def test_branching_process_matches_prediction(self):
        for seed in range(3):
            p = (0.2, 0.55, 0.25)
            stem, mature = tool.stem_counts(np.random.default_rng(seed), *p, 7, 30000)
            self.assertAlmostEqual(stem[-1].mean(), (2 * p[0] + p[1]) ** 7, delta=0.025)
            loss = tool.stem_loss_probability(*p, 7)
            self.assertAlmostEqual(np.mean(stem[-1] == 0), loss[-1], delta=0.012)
            self.assertAlmostEqual(mature[-1].mean(), tool.mean_differentiated(*p, 7), delta=0.1)

    def test_fate_dispersion_recovers_commitment_generation(self):
        for seed in range(3):
            fractions = tool.timed_fate_fractions(np.random.default_rng(seed), 3500, 0.3, 4, 7)
            np.testing.assert_allclose(16 * fractions, np.round(16 * fractions))
            self.assertAlmostEqual(tool.estimate_commitment_generation(fractions), 4, delta=0.12)
