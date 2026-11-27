import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestRankStability(unittest.TestCase):
    def test_ranks_desc(self):
        np.testing.assert_array_equal(tool.ranks_desc(np.array([3.0, 9.0, 1.0])), [2, 1, 3])

    def test_zero_noise_degenerate(self):
        for seed in (1, 2, 3):
            _, _, obs = tool.make_board(seed)
            rng = np.random.default_rng(seed)
            s = tool.rank_summary(tool.parametric_draws(obs, 0.0, 200, rng))
            r = tool.ranks_desc(obs.mean(1))
            np.testing.assert_array_equal(s["lo"], r)
            np.testing.assert_array_equal(s["hi"], r)
            self.assertEqual(s["p_top1"][np.argmin(r)], 1.0)

    def test_probabilities_sum(self):
        for seed in (4, 5, 6):
            _, _, obs = tool.make_board(seed)
            s = tool.rank_summary(tool.parametric_draws(obs, 1.5, 500, np.random.default_rng(seed)), top_k=3)
            self.assertAlmostEqual(s["p_top1"].sum(), 1.0, places=9)
            self.assertAlmostEqual(s["p_topk"].sum(), 3.0, places=9)

    def test_width_grows_with_noise(self):
        for seed in (7, 8, 9):
            _, _, obs = tool.make_board(seed)
            rng = np.random.default_rng(seed)
            w = [np.mean(np.subtract(*[tool.rank_summary(tool.parametric_draws(obs, sg, 800, rng))[k]
                                       for k in ("hi", "lo")])) for sg in (0.3, 1.0, 3.0)]
            self.assertLess(w[0], w[1])
            self.assertLess(w[1], w[2])

    def test_observed_rank_inside_interval(self):
        for seed in (10, 11, 12):
            _, _, obs = tool.make_board(seed)
            s = tool.rank_summary(tool.parametric_draws(obs, 1.0, 1000, np.random.default_rng(seed)))
            r = tool.ranks_desc(obs.mean(1))
            self.assertGreaterEqual(np.mean((r >= s["lo"]) & (r <= s["hi"])), 0.9)

    def test_metric_bootstrap_identical_columns(self):
        obs = np.tile(np.arange(5.0)[:, None], (1, 7))
        s = tool.rank_summary(tool.metric_bootstrap_draws(obs, 100, np.random.default_rng(0)))
        np.testing.assert_array_equal(s["lo"], s["hi"])

    def test_cli_payload(self):
        out = tool.run(seed=3, n_boot=300)
        self.assertEqual(len(out["teams"]), out["n_teams"])
        self.assertGreaterEqual(out["true_rank_coverage_noise_ci"], 0.5)


if __name__ == "__main__":
    unittest.main()
