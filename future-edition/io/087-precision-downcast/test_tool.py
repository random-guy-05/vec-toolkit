import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_087_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 4)


class TestDowncast(unittest.TestCase):
    def test_closed_form_float16_facts(self):
        self.assertEqual(float(np.spacing(np.float16(2048))), 2.0)
        r = T.downcast_report(np.array([2049.0, 2050.0, 65519.0, 65520.0, 1e5, 1e-8]), np.float16)
        self.assertEqual(r["overflow_to_inf"], 2)          # 65520 rounds to inf, as does 1e5
        self.assertEqual(r["flush_to_zero"], 1)
        self.assertEqual(r["integers_no_longer_exact"], 2)  # 2049 and 65519 are not representable
        self.assertEqual(r["exact_integer_limit"], 2048)

    def test_float32_relative_error_bound(self):
        for s in SEEDS:
            a = np.random.default_rng(s).lognormal(0, 3, 5000)
            r = T.downcast_report(a, np.float32)
            self.assertLessEqual(r["max_rel_err"], 2.0 ** -24 * (1 + 1e-12))
            self.assertEqual(r["overflow_to_inf"], 0)
            self.assertEqual(r["bytes"] * 2, r["bytes_float64"])

    def test_centring_fixes_float16_coords(self):
        for s in SEEDS:
            r = T.run(s)
            un16, ce16 = r["coords_uncentred"][1], r["coords_centred"][1]
            self.assertGreaterEqual(un16["spacing_at_max"], 8.0)
            self.assertGreater(un16["nn_changed_frac"], 0.08)
            self.assertLess(ce16["nn_changed_frac"], un16["nn_changed_frac"] / 2)
            self.assertLess(r["coords_uncentred"][0]["nn_changed_frac"], 0.01)
            self.assertGreater(r["raw_counts"][1]["overflow_to_inf"], 0)
            self.assertEqual(r["log1p_cp10k"][1]["overflow_to_inf"], 0)
            self.assertLess(r["log1p_cp10k"][1]["max_rel_err"], 2.0 ** -10)


if __name__ == "__main__":
    unittest.main()
