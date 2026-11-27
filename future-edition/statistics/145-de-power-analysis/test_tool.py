import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_145", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestDEPower(unittest.TestCase):
    def test_count_model_moments(self):
        rng = np.random.default_rng(0)
        lam = rng.gamma(1 / 0.5, 0.5 * 4.0, 200000)
        c = rng.poisson(lam)
        self.assertAlmostEqual(c.mean(), 4.0, delta=0.05)
        self.assertAlmostEqual(c.var(), 4.0 + 0.5 * 16.0, delta=0.4)

    def test_expected_delta(self):
        self.assertAlmostEqual(tool.expected_delta(5.0, 0.0, n_mc=50000), 0.0, delta=0.02)
        self.assertLess(tool.expected_delta(0.2, 1.0, n_mc=50000), 0.25)
        self.assertGreater(tool.expected_delta(5.0, 1.0, n_mc=50000), 0.4)

    def test_power_grows_with_cells_and_plateaus_for_low_expression(self):
        for seed in (1, 2, 3):
            rng = np.random.default_rng(seed)
            lo = tool.de_power(rng, 25, 5.0, 1.0, reps=4)
            hi = tool.de_power(rng, 300, 5.0, 1.0, reps=4)
            self.assertGreater(hi["power"], lo["power"] + 0.3)
            self.assertLess(hi["null_call_rate"], 0.05)
            low = tool.de_power(rng, 300, 0.2, 1.0, reps=4)
            self.assertLess(low["power"], 0.3)


if __name__ == "__main__":
    unittest.main()
