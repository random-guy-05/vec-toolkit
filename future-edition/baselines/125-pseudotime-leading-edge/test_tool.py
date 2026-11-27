import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)


class TestPseudotimeLeadingEdge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {s: tool.run(s) for s in SEEDS}

    def test_normal_helpers(self):
        self.assertAlmostEqual(tool.upper_quantile(0.025), 1.959964, places=5)
        self.assertAlmostEqual(tool.inverse_mills(0.5), 2 / math.sqrt(2 * math.pi), places=8)
        self.assertAlmostEqual(tool.truncated_var_ratio(0.5), 1 - 2 / math.pi, places=8)
        self.assertAlmostEqual(tool.truncated_var_ratio(1 - 1e-12), 1.0, places=6)

    def test_pseudotime_is_affine_along_drift(self):
        w = ds.make_world(4, comp_slope_sd=0.0)
        rng = np.random.default_rng(4)
        lp, _, Xp = tool.sample_jittered(w, 3.0, 2000, rng, 0.3)
        ll, _, Xl = tool.sample_jittered(w, 4.0, 2000, rng, 0.3)
        models = tool.fit_pseudotime(lp, Xp, ll, Xl, w.K, 4.0)
        for k, md in models.items():
            for h in (-0.5, 0.0, 0.7):
                pt = tool.pseudotime(models, np.array([k]), (md["m"] + h * md["d"])[None, :])
                self.assertAlmostEqual(float(pt[0]), 4.0 + h, places=10)
        # shifting every cell by h * d raises every pseudotime by exactly h
        pt0 = tool.pseudotime(models, ll, Xl)
        pt1 = tool.pseudotime(models, ll, tool.mean_shift(models, ll, Xl, 0.5))
        np.testing.assert_allclose(pt1 - pt0, 0.5, atol=1e-10)

    def test_selection_matches_truncated_normal_closed_forms(self):
        for s in SEEDS:
            for sc in self.runs[s]["scenarios"]:
                for sel in sc["selection"]:
                    g = sel["pseudotime_gain"]
                    self.assertLess(abs(g["empirical"] - g["closed_form"]), 0.08 * g["closed_form"])
                    m = sel["true_maturity_gain"]
                    self.assertLess(abs(m["empirical"] - m["closed_form"]), 0.04)
                    v = sel["pseudotime_var_ratio"]
                    self.assertLess(abs(v["empirical"] - v["closed_form"]), 0.05)

    def test_ordering_signal_only_with_maturity_spread(self):
        for s in SEEDS:
            real, null = self.runs[s]["scenarios"]
            sp = real["spearman_pseudotime_vs_maturity"]
            self.assertGreater(sp["empirical"], 0.7)
            self.assertLess(abs(sp["empirical"] - sp["pearson_closed_form"]), 0.08)
            self.assertLess(abs(null["spearman_pseudotime_vs_maturity"]["empirical"]), 0.1)
            for sel in null["selection"]:
                # selecting on noise: no real maturity gain, yet a clear pseudotime gain
                self.assertEqual(sel["true_maturity_gain"]["empirical"], 0.0)
                self.assertGreater(sel["pseudotime_gain"]["empirical"], 0.2)

    def test_leading_edge_is_mean_shift_with_collapsed_spread(self):
        for s in SEEDS:
            for sc in self.runs[s]["scenarios"]:
                spreads = []
                for p in sc["extrapolation"]:
                    m = p["methods"]
                    self.assertLess(abs(m["mean_shift"]["drift_spread_ratio"] - 1), 0.15)
                    self.assertLess(m["leading_edge"]["drift_spread_ratio"], 0.6)
                    spreads.append(m["leading_edge"]["drift_spread_ratio"])
                    self.assertLess(m["mean_shift"]["type_mean_rmse"], m["copy_last"]["type_mean_rmse"])
                    if p["horizon"] >= 0.5:
                        self.assertLess(m["mean_shift"]["energy"], m["copy_last"]["energy"])
                    if p["leading_edge_reached_horizon"]:
                        self.assertLess(m["leading_edge"]["type_mean_rmse"], 0.75 * m["copy_last"]["type_mean_rmse"])
                self.assertTrue(spreads[0] > spreads[1] > spreads[2])
                last = sc["extrapolation"][-1]["methods"]
                self.assertGreater(last["leading_edge"]["energy"], last["mean_shift"]["energy"])

    def test_reach_is_capped_without_maturity_spread(self):
        for s in SEEDS:
            p = self.runs[s]["scenarios"][1]["extrapolation"][-1]
            self.assertFalse(p["leading_edge_reached_horizon"])
            self.assertEqual(p["leading_edge_cells_selected_per_type"], 10)

    def test_deterministic(self):
        self.assertEqual(tool.run(7), self.runs[7])


if __name__ == "__main__":
    unittest.main()
