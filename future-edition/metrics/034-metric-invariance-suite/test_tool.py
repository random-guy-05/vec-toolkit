import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

T, F = True, False
# columns: cell_perm, rot_pred, trans_pred, mirror_pred, rot_both, scale_coords, scale_expr,
#          shift_expr, gene_perm_both, gene_perm_pred_only
EXPECTED = {
    "mean_profile_mse":     [T, T, T, T, T, T, F, F, T, F],
    "mmd_fixed_sigma":      [T, T, T, T, T, T, F, F, T, F],
    "mmd_median_pooled":    [T, T, T, T, T, T, F, F, T, F],
    "energy":               [T, T, T, T, T, T, F, F, T, F],
    "d2_normalised":        [T, T, T, T, T, T, T, T, T, T],
    "occupancy_dice":       [T, F, F, F, F, F, T, T, T, T],
    "sliced_wasserstein":   [T, F, F, F, F, F, T, T, T, T],
    "scale_log_ratio_rms":  [T, T, T, T, T, F, T, T, T, T],
    "variogram_normalised": [T, T, T, T, T, F, T, T, T, F],
}
COLS = ["cell_permutation", "rotate_pred", "translate_pred", "mirror_pred", "rotate_both",
        "scale_coords_pred_1.3", "scale_expr_pred_x2", "shift_expr_pred_+1",
        "gene_permutation_both", "gene_permutation_pred_only"]


class TestInvariance(unittest.TestCase):
    def test_table_matches_theory(self):
        for seed in range(3):
            tab = tool.run(seed)["invariant_table"]
            for m, exp in EXPECTED.items():
                got = [tab[m][c] for c in COLS]
                self.assertEqual(got, exp, f"seed {seed} metric {m}")

    def test_custom_metric_plugs_in(self):
        import numpy as np
        rng = np.random.default_rng(0)
        pe, px, te, tx = tool.synthetic_pair(rng, n=80, g=4)
        out = tool.check_invariance({"n_cells": lambda a, b, c, d: float(len(a))}, pe, px, te, tx, rng)
        self.assertTrue(all(v for k, v in out["n_cells"].items() if k != "base"))


if __name__ == "__main__":
    unittest.main()
