import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestCadence(unittest.TestCase):
    def test_exact_null_is_distribution_with_right_mean(self):
        ev = tool.make_events(3)
        ta, tb = ev["acct-01"], ev["acct-02"]
        vals, probs = tool.exact_shift_null(ta, tb, 10.0)
        self.assertAlmostEqual(probs.sum(), 1.0, places=9)
        mean = float((vals * probs).sum())
        self.assertAlmostEqual(mean, len(ta) * tool.union_length(tb, 10.0) / tool.T_MIN, places=6)

    def test_exact_null_matches_monte_carlo(self):
        rng = np.random.default_rng(0)
        ta = np.sort(rng.uniform(0, 600, 30))
        tb = np.sort(rng.uniform(0, 600, 30))
        vals, probs = tool.exact_shift_null(ta, tb, 15.0, period=600.0)
        sims = [tool.follow_count(ta, tb, 15.0, 600.0, s) for s in rng.uniform(0, 600, 4000)]
        for v, p in zip(vals, probs):
            self.assertAlmostEqual(np.mean(np.array(sims) == v), p, delta=0.03)

    def test_planted_order_found_not_reversed(self):
        for seed in (1, 2, 3, 7):
            out = tool.run(seed)
            chain = {tuple(x) for x in out["significant_chain"]}
            self.assertIn(("G1", "G2"), chain)
            self.assertIn(("G2", "G3"), chain)
            self.assertNotIn(("G2", "G1"), chain)
            self.assertNotIn(("G3", "G2"), chain)

    def test_background_false_positives_rare(self):
        false = 0
        for seed in (4, 5, 6, 8):
            for a, b in tool.run(seed)["significant_chain"]:
                false += not (a.startswith("G") and b.startswith("G"))
        self.assertLessEqual(false, 1)


if __name__ == "__main__":
    unittest.main()


class TestSessionNull(unittest.TestCase):
    def test_binom_sf(self):
        self.assertAlmostEqual(tool.binom_sf(1, 3, 0.5), 0.875)
        self.assertEqual(tool.binom_sf(0, 5, 0.1), 1.0)

    def test_session_null_calibrated(self):
        rng = np.random.default_rng(1)
        ta = np.sort(rng.uniform(0, tool.T_MIN, 40))
        hits, n = 0, 0
        for _ in range(3000):
            tb = rng.uniform(0, tool.T_MIN, 1)
            s, ns, q, _ = tool.session_test(ta, tb, 30.0)
            hits += s
            n += 1
        self.assertAlmostEqual(hits / n, q, delta=0.006)

    def test_session_starts(self):
        np.testing.assert_array_equal(tool.session_starts(np.array([0.0, 10, 20, 200, 210, 500])), [0, 200, 500])

    def test_single_shift_floor(self):
        out = tool.run(7)
        g = [r for r in out["top_pairs"] if r["from"] == "G1" and r["to"] == "G2"][0]
        self.assertGreater(g["p_single_shift"], out["bonferroni_threshold"])
        self.assertLess(g["p_session"], out["bonferroni_threshold"])
