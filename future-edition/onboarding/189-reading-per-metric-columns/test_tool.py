import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestFingerprints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = [tool.run(s) for s in (0, 1, 2, 3, 7)]

    def test_patterns_match_and_are_distinct(self):
        for r in self.runs:
            self.assertTrue(r["patterns_match_expected"], r["defect_fingerprints"])
            self.assertTrue(r["patterns_all_distinct"])

    def test_shuffle_only_moves_spatial(self):
        for r in self.runs:
            z = r["defect_fingerprints"]["shuffled_space"]["z_by_metric"]
            others = max(abs(z[k]) for k in z if k != "spatial")
            self.assertGreater(z["spatial"], 5 * others)
            self.assertLess(others, tool.Z_MOVE)

    def test_composition_error_leaks_into_de(self):
        for r in self.runs:
            z = r["defect_fingerprints"]["wrong_composition"]["z_by_metric"]
            self.assertGreater(z["composition"], 5)
            self.assertGreater(z["de_direction"], 5)
            self.assertLess(abs(z["spatial"]), 0.2 * z["composition"])

    def test_metric_identities(self):
        world = tool.make_world(0)
        rng = np.random.default_rng(0)
        t = tool.sample(rng, world)
        ref = tool.sample(rng, world, change_sign=0.0)
        m = tool.toy_metrics(t, t, ref, world["base"] + world["change"])
        self.assertAlmostEqual(m["expression"], 0.0)
        self.assertAlmostEqual(m["composition"], 0.0)
        self.assertAlmostEqual(m["spatial"], 0.0)
        self.assertAlmostEqual(m["de_direction"], 0.0, places=9)


if __name__ == "__main__":
    unittest.main()
