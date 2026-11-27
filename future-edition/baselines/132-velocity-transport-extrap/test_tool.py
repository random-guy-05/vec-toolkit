import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)


class TestVelocityTransport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = {s: tool.run(s) for s in SEEDS}
    def test_matching_invariants(self):
        for s in SEEDS:
            r = self.R[s]
            self.assertTrue(r["matching_is_permutation"])
            self.assertLess(r["mean_displacement_equals_mean_difference"], 1e-10)
            self.assertGreater(r["same_type_match_fraction"], 0.8)

    def test_1d_ot_is_quantile_matching(self):
        rng = np.random.default_rng(0)
        a = rng.normal(size=(60, 1)); b = rng.normal(2, 1.5, size=(60, 1))
        col = tool.ot_match(a, b)
        np.testing.assert_array_equal(np.argsort(np.argsort(a[:, 0])), np.argsort(np.argsort(b[col, 0])))

    def test_all_neighbours_reduces_to_global_shift(self):
        w = ds.make_world(4, comp_slope_sd=0.0)
        rng = np.random.default_rng(4)
        _, X0 = ds.sample_cells(w, 1.0, 120, rng)
        _, X1 = ds.sample_cells(w, 2.0, 120, rng)
        np.testing.assert_allclose(tool.velocity_transport(X0, X1, 2.0, k=120),
                                   tool.global_shift(X0, X1, 2.0), atol=1e-10)

    def test_transport_beats_global_shift_with_type_specific_velocity(self):
        for s in SEEDS:
            res = self.R[s]["results"]
            for h in ("h=1", "h=2"):
                v = res[h]["velocity_transport"]["type_mean_rmse"]
                self.assertLess(v, res[h]["global_mean_shift"]["type_mean_rmse"], (s, h))
                self.assertLess(v, res[h]["copy_last"]["type_mean_rmse"], (s, h))

    def test_constant_velocity_world_recovers_shift(self):
        for s in SEEDS:
            c = self.R[s]["constant_velocity_world_h2"]
            self.assertLess(c["velocity_transport"], 0.55 * c["copy_last"])
            self.assertLessEqual(c["global_mean_shift"], c["velocity_transport"] + 0.02)

    def test_smoothing_controls_spread(self):
        for s in SEEDS:
            sw = self.R[s]["k_sweep_h1"]
            ratios = [sw[f"k={k}"]["within_type_var_ratio"] for k in (3, 10, 25, 75)]
            self.assertTrue(all(x > y for x, y in zip(ratios, ratios[1:])), (s, ratios))
            self.assertGreater(ratios[0], 1.0)

    def test_deterministic(self):
        self.assertEqual(tool.run(7), self.R[7])


if __name__ == "__main__":
    unittest.main()
