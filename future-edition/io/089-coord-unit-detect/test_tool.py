import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_089_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 3)


class TestUnits(unittest.TestCase):
    def test_units_recovered(self):
        for s in SEEDS:
            for name, C, truth in T.variants(np.random.default_rng(s)):
                if truth is None:
                    continue
                r = T.detect_units(C)
                self.assertEqual(r["best_unit"], truth, (s, name))
                self.assertEqual(r["verdict"], "unambiguous")

    def test_nn_scales_linearly(self):
        for s in SEEDS:
            C = T.make_tissue(np.random.default_rng(s), n=800)
            d1 = np.median(T.nn_distances(C)); d2 = np.median(T.nn_distances(C * 3.7))
            self.assertAlmostEqual(d2 / d1, 3.7, places=6)
            self.assertTrue(8.0 < d1 < 12.5)

    def test_axis_flags(self):
        for s in SEEDS:
            v = {n: C for n, C, _ in T.variants(np.random.default_rng(s))}
            self.assertEqual(T.axis_checks(v["um"])[2]["flags"], [])
            self.assertIn("integer_levels_section_index?", T.axis_checks(v["z_section_index"])[2]["flags"])
            self.assertIn("constant_axis", T.axis_checks(v["flat_z"])[2]["flags"])

    def test_translation_invariant(self):
        C = T.make_tissue(np.random.default_rng(5), n=600)
        a = T.detect_units(C)["median_nn"]; b = T.detect_units(C + 1000.0)["median_nn"]
        self.assertAlmostEqual(a, b, places=6)


if __name__ == "__main__":
    unittest.main()
