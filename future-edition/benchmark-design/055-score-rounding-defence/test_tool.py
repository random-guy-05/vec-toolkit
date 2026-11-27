import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("bd055_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestRounding(unittest.TestCase):
    def setUp(self):
        self.runs = [tool.run_demo(s, reps=10)["by_decimals"] for s in range(3)]

    def test_coarser_rounding_larger_error(self):
        for r in self.runs:
            self.assertLess(r["decimals=6"]["attack_rmse_probe_scale_1"], r["decimals=1"]["attack_rmse_probe_scale_1"])
            self.assertLess(r["decimals=1"]["attack_rmse_probe_scale_1"], r["decimals=0"]["attack_rmse_probe_scale_1"] + 1e-12)

    def test_large_probes_defeat_rounding_unless_floored(self):
        for r in self.runs:
            d0 = r["decimals=0"]
            self.assertLess(d0["attack_rmse_probe_scale_30"], 0.5 * d0["attack_rmse_probe_scale_1"])
            self.assertGreater(d0["attack_rmse_probe_scale_30_with_floor0"], 0.8)

    def test_honest_cost_monotone(self):
        for r in self.runs:
            self.assertGreaterEqual(r["decimals=6"]["honest_rank_tau"], r["decimals=0"]["honest_rank_tau"])
            self.assertGreater(r["decimals=0"]["honest_tied_pairs"], r["decimals=3"]["honest_tied_pairs"])

    def test_exact_recovery_without_rounding(self):
        rng = np.random.default_rng(0)
        self.assertLess(tool.attack_rmse(rng.normal(size=4), 12, 1.0, 10, rng), 1e-6)


if __name__ == "__main__":
    unittest.main()
