import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestResponse(unittest.TestCase):
    def test_exact_non_responses(self):
        for seed in range(3):
            c = tool.run(seed, n_rep=3)["curves"]
            for m in ("d2_tv", "dice", "scale_log_ratio"):  # coordinates untouched
                for ax in ("expression_noise", "composition_relabel", "spatial_shuffle"):
                    self.assertEqual(len(set(c[ax][m])), 1, (ax, m))
            # expression untouched; (nbhd_sim does move: a fixed radius covers different cells)
            self.assertEqual(len(set(c["coordinate_scale"]["mmd_expr"])), 1)
            self.assertEqual(len(set(c["coordinate_scale"]["d2_tv"])), 1)  # normalised D2
            self.assertEqual(len(set(c["spatial_shuffle"]["mmd_expr"])), 1)  # same cells, new places

    def test_expected_responses(self):
        for seed in range(3):
            out = tool.run(seed, n_rep=3)
            z, c = out["shift_at_full_strength_in_replicate_sd"], out["curves"]
            self.assertGreater(z["expression_noise"]["mmd_expr"], 3)
            self.assertGreater(z["spatial_shuffle"]["variogram_norm"], 3)
            self.assertGreater(z["spatial_shuffle"]["nbhd_sim"], 3)
            self.assertGreater(z["coordinate_scale"]["dice"], 3)
            # rms(1.3 x) = 1.3 rms(x): final value is |log 1.3 +/- v0| exactly (v0 = unscaled value, sign unknown)
            v0, v1 = c["coordinate_scale"]["scale_log_ratio"][0], c["coordinate_scale"]["scale_log_ratio"][-1]
            lg = 0.262364264
            self.assertLess(min(abs(v1 - (lg + v0)), abs(v1 - abs(lg - v0))), 2e-4)


if __name__ == "__main__":
    unittest.main()
