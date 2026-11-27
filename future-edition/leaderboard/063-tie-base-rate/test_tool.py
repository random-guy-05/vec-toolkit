import itertools
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestBaseRate(unittest.TestCase):
    def test_poisson_binomial_bruteforce(self):
        q = [0.1, 0.3, 0.05, 0.6]
        for k in range(5):
            brute = 0.0
            for bits in itertools.product((0, 1), repeat=4):
                if sum(bits) >= k:
                    brute += np.prod([p if b else 1 - p for p, b in zip(q, bits)])
            self.assertAlmostEqual(tool.poisson_binomial_sf(q, k), brute, places=12)

    def test_analytic_matches_monte_carlo_lattice(self):
        rng = np.random.default_rng(3)
        n = 400
        vals = np.stack([rng.integers(0, 12, n), rng.integers(0, 20, n), rng.integers(0, 8, n)], 1).astype(float)
        q = [tool.collision_prob(vals[:, i]) for i in range(3)]
        counts = tool.pair_tie_counts(vals, [0, 1, 2])
        emp = sum(c >= 2 for c in counts.values()) / (n * (n - 1) / 2)
        self.assertAlmostEqual(tool.poisson_binomial_sf(q, 2), emp, delta=0.15 * emp)

    def test_lattice_inflates_base_rate(self):
        for seed in (1, 2, 3):
            t = tool.run(seed)["table"]
            get = {(r["metric_set"], r["min_ties"]): r for r in t}
            a, c = get[("all_metrics", 2)], get[("continuous_only", 2)]
            self.assertGreater(a["analytic_base_rate"], 1000 * c["analytic_base_rate"])
            self.assertGreater(a["flagged_cross_team_pairs"], 50)

    def test_calibrated_rule_recovers_plants(self):
        for seed in (4, 5, 6, 7):
            out = tool.run(seed)
            r = [x for x in out["table"] if x["metric_set"] == "continuous_only" and x["min_ties"] == 2][0]
            self.assertEqual(r["planted_recovered"], out["n_planted"])
            self.assertLess(r["expected_false_flags"], 1.0)
            self.assertLessEqual(r["flagged_cross_team_pairs"], out["n_planted"] + 1)


if __name__ == "__main__":
    unittest.main()
