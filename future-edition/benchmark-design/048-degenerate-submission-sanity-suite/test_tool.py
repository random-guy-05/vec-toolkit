import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("bd048_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestSanity(unittest.TestCase):
    def test_mean_scorer_rewards_constant(self):
        for s in range(5):
            r = tool.run_demo(s)["mean_profile_correlation"]
            self.assertGreater(r["skill"]["constant_truth_mean"], 95)
            self.assertIn("constant_truth_mean", r["flagged"])

    def test_energy_scorer_passes(self):
        for s in range(5):
            r = tool.run_demo(s)["energy_distance"]
            self.assertEqual(r["flagged"], [])

    def test_floor_anchor_exact(self):
        for s in range(3):
            for name in tool.SCORERS:
                self.assertAlmostEqual(tool.run_demo(s)[name]["skill"]["previous_stage_copy"], 50.0, places=6)

    def test_energy_zero_on_identical(self):
        x = np.random.default_rng(0).normal(size=(30, 4))
        self.assertAlmostEqual(tool.energy_distance(x, x), 0.0, places=9)


if __name__ == "__main__":
    unittest.main()
