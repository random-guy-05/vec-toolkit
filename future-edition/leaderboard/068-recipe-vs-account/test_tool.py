import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestRecipeVsAccount(unittest.TestCase):
    def test_same_seed_equals_one_file(self):
        for seed in (1, 2, 3, 7):
            out = tool.run(seed, reps=20)
            self.assertTrue(out["same_seed_recipe_indistinguishable_from_one_file"])
            s = out["scenarios"]["one_file_two_accounts"]
            self.assertEqual(s["exact_ties"], len(tool.METRICS))
            self.assertEqual(s["max_abs_diff"], 0.0)
            self.assertAlmostEqual(s["profile_cosine"], 1.0, places=6)

    def test_new_seed_recipe_no_ties_but_similar(self):
        for seed in (4, 5, 6):
            out = tool.run(seed, reps=200)
            self.assertEqual(out["scenarios"]["recipe_new_seed"]["exact_ties"], 0)
            c = out["profile_cosine_over_200_pairs"]
            self.assertGreater(c["recipe_new_seed_median"], c["independent_median"] + 0.3)

    def test_recipe_output_deterministic(self):
        rec = (3, np.full(len(tool.METRICS), 60.0))
        np.testing.assert_array_equal(tool.recipe_output(rec, 5), tool.recipe_output(rec, 5))
        self.assertFalse(np.array_equal(tool.recipe_output(rec, 5), tool.recipe_output(rec, 6)))

    def test_profile_centering(self):
        board = np.random.default_rng(0).normal(size=(101, 4))
        med = np.median(board, axis=0)
        np.testing.assert_allclose(tool.profile(med, board), 0.0, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
