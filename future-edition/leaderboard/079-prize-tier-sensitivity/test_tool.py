import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

SEEDS = (1, 2, 3, 4, 7)


def positions(rank):
    return {t: i for i, t in enumerate(rank)}


class TestPrizeTierSensitivity(unittest.TestCase):
    def test_team_best_brute_force(self):
        for s in SEEDS:
            teams, scores, _ = tool.make_board(s)
            keep = np.random.default_rng(s).random(len(scores)) > 0.3
            best = tool.team_best(teams, scores, keep)
            for t in set(teams):
                m = (teams == t) & keep
                if m.any():
                    self.assertEqual(best[t], float(scores[m].max()))
                else:
                    self.assertNotIn(t, best)

    def test_infinite_threshold_is_no_op(self):
        for s in SEEDS:
            teams, scores, flags = tool.make_board(s)
            base = tool.apply_policy(teams, scores, flags, math.inf, "keep_all")
            for pol in ("drop_rows", "drop_team"):
                self.assertEqual(tool.apply_policy(teams, scores, flags, math.inf, pol), base)
            r = tool.run(s, n_draws=20)
            self.assertEqual(r["threshold_sweep"][0]["drop_rows"]["n_tier_moves"], 0)

    def test_unflagged_teams_never_lose_places(self):
        for s in SEEDS:
            teams, scores, flags = tool.make_board(s)
            flagged = {teams[r] for r, _ in flags}
            Ts = [math.inf] + sorted({b for _, b in flags}, reverse=True)
            for pol in ("drop_rows", "drop_team"):
                prev = positions(tool.apply_policy(teams, scores, flags, Ts[0], pol))
                for T in Ts[1:]:
                    cur = positions(tool.apply_policy(teams, scores, flags, T, pol))
                    for t in cur:
                        if t not in flagged:
                            self.assertLessEqual(cur[t], prev[t])
                    prev = cur
            for T in Ts:
                pr = positions(tool.apply_policy(teams, scores, flags, T, "drop_rows"))
                pt = positions(tool.apply_policy(teams, scores, flags, T, "drop_team"))
                for t in pt:
                    if t not in flagged:
                        self.assertLessEqual(pt[t], pr[t])

    def test_flagged_team_best_never_rises(self):
        for s in SEEDS:
            teams, scores, flags = tool.make_board(s)
            b0 = tool.team_best(teams, scores, np.ones(len(scores), bool))
            for T in sorted({b for _, b in flags}):
                keep = np.ones(len(scores), bool)
                keep[[r for r, b in flags if b >= T]] = False
                for t, v in tool.team_best(teams, scores, keep).items():
                    self.assertLessEqual(v, b0[t])

    def test_non_best_flag_is_never_decisive(self):
        for s in SEEDS:
            hinge = tool.run(s, n_draws=20)["single_flag_hinge"]
            self.assertTrue(any(not h["is_team_best_row"] for h in hinge))
            for h in hinge:
                if not h["is_team_best_row"]:
                    self.assertFalse(h["podium_changes_alone"])
                    self.assertEqual(h["tier_moves_alone"], [])
            self.assertTrue(any(h["podium_changes_alone"] for h in hinge))

    def test_breakpoints_are_flag_values_with_a_change(self):
        for s in SEEDS:
            r = tool.run(s, n_draws=20)
            bits = {b for _, b in tool.make_board(s)[2]}
            for pol, bps in r["podium_breakpoints"].items():
                prev = r["baseline"]["podium"]
                sweep = {row["T"]: row[pol]["podium"] for row in r["threshold_sweep"]}
                for bp in bps:
                    self.assertIn(bp["T"], bits)
                    self.assertEqual(sweep[bp["T"]], bp["podium"])
                    self.assertNotEqual(bp["podium"], prev)
                    prev = bp["podium"]

    def test_margins_and_probabilities(self):
        for s in SEEDS:
            r = tool.run(s, sigma=0.7, n_draws=20)
            for m in r["baseline"]["margins"].values():
                self.assertGreaterEqual(m["gap"], 0)
                self.assertAlmostEqual(m["gap_over_noise"], round(m["gap"] / (0.7 * math.sqrt(2)), 2), places=1)
            teams, scores, flags = tool.make_board(s)
            p = tool.podium_probability(teams, scores, flags, 20.0, "drop_rows", 0.5, 100,
                                        np.random.default_rng(0), top=100)
            self.assertAlmostEqual(sum(p.values()), 3.0, places=6)
            self.assertTrue(all(0 <= v <= 1 for v in p.values()))

    def test_deterministic(self):
        self.assertEqual(tool.run(7), tool.run(7))


if __name__ == "__main__":
    unittest.main()
