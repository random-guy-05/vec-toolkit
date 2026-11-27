import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_156", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestSequential(unittest.TestCase):
    def test_single_look_boundary_is_1_96(self):
        self.assertAlmostEqual(tool.calibrate([20], "pocock", n_sims=200000), 1.96, delta=0.03)

    def test_known_pocock_constant_two_looks(self):
        # Pocock (1977): two equally spaced looks, alpha 0.05 two-sided -> 2.178
        self.assertAlmostEqual(tool.calibrate([10, 20], "pocock", n_sims=200000), 2.178, delta=0.03)

    def test_peeking_inflates_and_boundaries_control(self):
        looks = list(range(3, 31))
        for seed in (1, 2):
            r = tool.compare(np.random.default_rng(seed), looks, 0.0, n_sims=15000)
            self.assertGreater(r["naive_peek_every_look"]["reject_rate"], 0.15)
            for k in ("pocock", "obrien_fleming", "single_look_at_end"):
                self.assertAlmostEqual(r[k]["reject_rate"], 0.05, delta=0.01)
            self.assertLess(r["bonferroni_over_looks"]["reject_rate"], 0.05)

    def test_sequential_saves_seeds_under_effect(self):
        r = tool.compare(np.random.default_rng(3), list(range(3, 31)), 0.8, n_sims=10000)
        self.assertLess(r["pocock"]["mean_seeds_used"], 30)
        self.assertLess(r["obrien_fleming"]["mean_seeds_used"], 30)
        self.assertGreater(r["obrien_fleming"]["reject_rate"], r["bonferroni_over_looks"]["reject_rate"])


if __name__ == "__main__":
    unittest.main()
