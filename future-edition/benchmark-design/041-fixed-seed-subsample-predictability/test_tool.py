import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("bd041_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestFixedSeed(unittest.TestCase):
    def test_attack_identical_under_fixed_seed(self):
        for s in range(4):
            r = tool.run_demo(s, n_rows=800, m=200, n_truth=300)
            f = r["fixed_seed_policy"]
            self.assertEqual(f["honest_energy"], f["attack_energy"])
            self.assertEqual(f["predicted_rows_hit_rate"], 1.0)

    def test_salt_and_all_rows_expose_attack(self):
        for s in range(4):
            r = tool.run_demo(s, n_rows=800, m=200, n_truth=300)
            for pol in ("salted_seed_policy", "score_all_rows_policy"):
                self.assertGreater(r[pol]["attack_energy"], r[pol]["honest_energy"] + 0.5)
            self.assertLess(abs(r["salted_seed_policy"]["predicted_rows_hit_rate"] - 0.25), 0.1)

    def test_salted_seed_properties(self):
        x = np.arange(12.0).reshape(3, 4)
        self.assertEqual(tool.salted_seed(b"k", x), tool.salted_seed(b"k", x.copy()))
        self.assertNotEqual(tool.salted_seed(b"k", x), tool.salted_seed(b"j", x))
        y = x.copy(); y[0, 0] += 1
        self.assertNotEqual(tool.salted_seed(b"k", x), tool.salted_seed(b"k", y))

    def test_energy_distance_zero_on_self(self):
        rng = np.random.default_rng(1)
        x = rng.normal(size=(50, 3))
        self.assertAlmostEqual(tool.energy_distance(x, x), 0.0, places=9)


if __name__ == "__main__":
    unittest.main()
