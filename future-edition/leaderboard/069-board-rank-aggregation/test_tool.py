import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestAggregation(unittest.TestCase):
    def test_dominant_team_wins_everywhere(self):
        for seed in (1, 2, 3):
            _, s = tool.make_scores(seed, p_missing=0.0)
            s[0] = np.nanmax(s, 0) + 1.0
            for v in tool.aggregate(s).values():
                self.assertEqual(tool.order(v)[0], 0)

    def test_rank_rules_invariant_to_monotone_transform(self):
        for seed in (4, 5, 6):
            _, s = tool.make_scores(seed)
            t = s.copy()
            t[:, 1] = np.exp(t[:, 1] / 10.0)
            t[:, 3] = 3 * t[:, 3] - 50
            a, b = tool.aggregate(s), tool.aggregate(t)
            for k in ("mean_rank", "borda_missing", "copeland"):
                np.testing.assert_allclose(a[k], b[k])

    def test_mean_score_is_scale_dependent(self):
        changed = 0
        for seed in range(10):
            _, s = tool.make_scores(seed)
            t = s.copy()
            t[:, 1] = 10 * t[:, 1]
            changed += tool.order(tool.aggregate(s)["mean_score"])[0] != tool.order(tool.aggregate(t)["mean_score"])[0]
        self.assertGreater(changed, 0)

    def test_borda_equals_mean_rank_without_missing(self):
        _, s = tool.make_scores(8, p_missing=0.0)
        a = tool.aggregate(s)
        self.assertEqual(tool.kendall_tau_a(a["borda_missing"], a["mean_rank"]), 1.0)

    def test_board_ranks_ties(self):
        s = np.array([[3.0], [3.0], [1.0], [np.nan]])
        np.testing.assert_array_equal(tool.board_ranks(s)[:3, 0], [1.5, 1.5, 3.0])
        self.assertTrue(np.isnan(tool.board_ranks(s)[3, 0]))


if __name__ == "__main__":
    unittest.main()
