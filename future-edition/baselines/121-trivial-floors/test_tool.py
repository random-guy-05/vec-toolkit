import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)


class TestTrivialFloors(unittest.TestCase):
    def test_copy_last_matches_closed_form(self):
        for s in SEEDS:
            r = tool.run(s)
            for h in ("h=2", "h=3"):
                got = r["extrapolation"][h]["copy_last"]["type_mean_rmse"]
                cf = r["extrapolation"][h]["closed_form_type_mean_rmse"]["copy_last"]
                self.assertAlmostEqual(got, cf, delta=0.15 * cf + 0.03, msg=(s, h))

    def test_error_grows_linearly_with_horizon(self):
        for s in SEEDS:
            ratio = tool.run(s)["error_growth_ratio_h3_over_h1"]
            self.assertTrue(2.2 < ratio < 3.6, (s, ratio))

    def test_pooled_mean_matches_exact_formula(self):
        for s in SEEDS:
            r = tool.run(s)
            for h in ("h=1", "h=3"):
                got = r["extrapolation"][h]["train_mean"]["type_mean_rmse"]
                cf = r["extrapolation"][h]["closed_form_type_mean_rmse"]["train_mean"]
                self.assertAlmostEqual(got, cf, delta=0.12 * cf + 0.03, msg=(s, h))

    def test_centre_bias_comes_only_from_composition_drift(self):
        # symmetric stages around the target: zero bias when composition is frozen
        w = ds.make_world(3, comp_slope_sd=0.0)
        self.assertLess(tool.closed_form_pooled_rmse(w, 2.0, [0, 1, 3, 4]), 1e-12)
        w2 = ds.make_world(3)
        self.assertGreater(tool.closed_form_pooled_rmse(w2, 2.0, [0, 1, 3, 4]), 1e-3)
        for s in SEEDS:
            it = tool.run(s)["interpolation"]
            cf = it["closed_form_type_mean_rmse"]
            self.assertEqual(cf["train_mean_if_composition_frozen"], 0.0)
            self.assertAlmostEqual(it["train_mean"]["type_mean_rmse"], cf["train_mean"], delta=0.06)

    def test_pooled_variance_inflation_formula(self):
        for s in SEEDS:
            v = tool.run(s)["pooled_variance_inflation"]
            self.assertGreater(v["corr_excess_vs_closed_form"], 0.85)
            self.assertAlmostEqual(v["mean_excess_variance"], v["closed_form_mean_b2_var_t"],
                                   delta=0.3 * v["closed_form_mean_b2_var_t"] + 0.02)

    def test_oracle_beats_floors(self):
        for s in SEEDS:
            e = tool.run(s)["extrapolation"]["h=3"]
            self.assertLess(e["oracle_resample"]["energy"], e["copy_last"]["energy"])
            self.assertLess(e["oracle_resample"]["energy"], e["train_mean"]["energy"])

    def test_deterministic(self):
        self.assertEqual(tool.run(5), tool.run(5))


if __name__ == "__main__":
    unittest.main()
