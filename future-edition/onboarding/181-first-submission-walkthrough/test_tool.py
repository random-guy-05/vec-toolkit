import os
import sys
import tempfile
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

SEEDS = [0, 1, 2, 3, 7]


class TestWalkthrough(unittest.TestCase):
    def test_floor_is_50_and_ceiling_is_100(self):
        for s in SEEDS:
            ch = tool.make_toy_challenge(s)
            rng = np.random.default_rng(s)
            a, b, dfl, dce = tool.toy_score_setup(ch, rng)
            self.assertAlmostEqual(tool.toy_skill(dfl, dfl, dce), 50.0)
            self.assertAlmostEqual(tool.toy_skill(tool.toy_distance(a, b), dfl, dce), 100.0)
            self.assertLess(dce, dfl)

    def test_trend_baseline_fixes_composition(self):
        wins = 0
        for s in SEEDS:
            ch = tool.make_toy_challenge(s)
            _, lc = tool.baseline_copy_last(ch)
            _, lt = tool.baseline_trend(ch, np.random.default_rng(s))
            wins += tool.composition_error(lt, 3.0) < tool.composition_error(lc, 3.0)
        self.assertGreaterEqual(wins, 4)

    def test_checks_catch_defects(self):
        ch = tool.make_toy_challenge(1)
        X, _ = tool.baseline_copy_last(ch)
        self.assertTrue(tool.check_prediction(X, 40, 1500)["all_pass"])
        bad = X.astype(float); bad[3, 3] = -1
        self.assertFalse(tool.check_prediction(bad, 40, 1500)["non_negative"])
        bad = X.astype(float); bad[0, 0] = 0.5
        self.assertFalse(tool.check_prediction(bad, 40, 1500)["integer_valued"])
        self.assertFalse(tool.check_prediction(X[:, :39], 40, 1500)["gene_count_matches"])
        self.assertFalse(tool.check_prediction(X, 40, 100)["within_cell_limit"])
        bad = X.astype(float); bad[0, 0] = np.nan
        self.assertFalse(tool.check_prediction(bad, 40, 1500)["all_finite"])

    def test_trend_beats_copy_last_on_toy_skill(self):
        wins = 0
        for s in SEEDS:
            r = tool.run(s)["step2_4_baselines"]
            wins += r["trend"]["toy_skill"] > r["copy_last"]["toy_skill"]
        self.assertGreaterEqual(wins, 4)

    def test_save_roundtrip_and_determinism(self):
        r1 = tool.run(5)
        r2 = tool.run(5)
        self.assertEqual(r1, r2)
        ch = tool.make_toy_challenge(5)
        X, _ = tool.baseline_trend(ch, np.random.default_rng(0))
        with tempfile.TemporaryDirectory() as d:
            p = tool.save_bundle(os.path.join(d, "p.npz"), X, ch["gene_names"], 3.0)
            z = np.load(p)
            np.testing.assert_array_equal(z["X"], X)
            self.assertEqual(list(z["gene_names"]), ch["gene_names"])


if __name__ == "__main__":
    unittest.main()
