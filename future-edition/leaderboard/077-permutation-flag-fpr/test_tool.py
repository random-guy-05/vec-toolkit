import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestPermutationFPR(unittest.TestCase):
    def test_permutation_preserves_columns(self):
        vals, _, _ = tool.make_board(1)
        st = tool.strata_of(vals, 10)
        p = tool.permute_columns(vals, np.random.default_rng(0), st)
        for m in range(vals.shape[1]):
            for s in range(10):
                np.testing.assert_array_equal(np.sort(vals[st == s, m]), np.sort(p[st == s, m]))

    def test_familywise_rate_on_clean_boards(self):
        """Threshold from one clean board's permutations; apply to fresh clean boards."""
        for cols in (tool.CONTINUOUS, list(range(7))):
            hits = 0
            vals, team, _ = tool.make_board(100, plant=False)
            thr = np.quantile(tool.null_max(vals, team, cols, 200, np.random.default_rng(1)), 0.95, method="higher")
            for seed in range(40):
                v, t, _ = tool.make_board(200 + seed, plant=False)
                s = tool.pair_scores(v, t, cols)
                hits += any(b > thr for b in s.values())
            self.assertLessEqual(hits / 40, 0.15)

    def test_unstratified_null_too_liberal_with_lattice(self):
        vals, team, _ = tool.make_board(100, plant=False)
        cols = list(range(7))
        plain = np.quantile(tool.null_max(vals, team, cols, 200, np.random.default_rng(1), n_strata=0), 0.95)
        strat = np.quantile(tool.null_max(vals, team, cols, 200, np.random.default_rng(1)), 0.95)
        self.assertGreater(strat, plain)

    def test_planted_flagged(self):
        for seed in (2, 3, 7):
            out = tool.run(seed, n_perm=100)
            self.assertEqual(out["continuous_only"]["planted_flagged"], 3)
            # lattice columns raise the bar, so partial copies can drop out; the full copy cannot
            self.assertGreaterEqual(out["all_metrics"]["planted_flagged"], 1)
            self.assertLessEqual(out["all_metrics"]["planted_flagged"], out["continuous_only"]["planted_flagged"])

    def test_lattice_raises_threshold(self):
        out = tool.run(4, n_perm=100)
        self.assertGreater(out["all_metrics"]["calibrated_threshold_bits"],
                           out["continuous_only"]["calibrated_threshold_bits"])
        self.assertGreater(out["all_metrics"]["naive_flags_on_one_null_board"], 10)


if __name__ == "__main__":
    unittest.main()
