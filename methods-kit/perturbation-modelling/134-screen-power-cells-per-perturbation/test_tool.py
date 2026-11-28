import importlib.util
import math
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_134_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestScreenPower(unittest.TestCase):
    def test_normal_quantiles(self):
        self.assertAlmostEqual(tool.norm_ppf(0.975), 1.959963985, places=7)
        for p in (0.001, 0.2, 0.5, 0.9):
            self.assertAlmostEqual(tool.norm_cdf(tool.norm_ppf(p)), p, places=10)

    def test_power_is_alpha_without_effect_and_monotone(self):
        self.assertAlmostEqual(tool.power(100, 0.0, 1.0, 0.2, alpha=0.05), 0.05, places=10)
        lfc = math.log(1.4)
        ps = [tool.power(n, lfc, 0.5, 0.2) for n in (20, 50, 100, 200, 400)]
        self.assertTrue(all(a < b for a, b in zip(ps, ps[1:])))
        self.assertLess(tool.power(100, lfc, 0.5, 0.5), tool.power(100, lfc, 0.5, 0.1))
        self.assertLess(tool.power(100, lfc, 0.2, 0.2), tool.power(100, lfc, 1.0, 0.2))
        self.assertLess(tool.power(100, lfc, 1.0, 0.2, alpha=1e-5), tool.power(100, lfc, 1.0, 0.2, alpha=0.05))

    def test_cells_needed_is_the_smallest_sufficient_n(self):
        for lfc, mu, phi, alpha in ((math.log(1.5), 0.5, 0.2, 0.05), (math.log(0.6), 2.0, 0.1, 1e-4),
                                    (math.log(2.0), 0.1, 0.3, 1e-3)):
            n = tool.cells_needed(lfc, mu, phi, alpha=alpha)
            self.assertGreaterEqual(tool.power(n, lfc, mu, phi, alpha=alpha), 0.8 - 1e-9)
            self.assertLess(tool.power(n - 1, lfc, mu, phi, alpha=alpha), 0.8 + 1e-4)

    def test_extra_controls_saturate(self):
        lfc, mu, phi = math.log(1.5), 0.5, 0.2
        za, zb = tool.norm_ppf(0.975), tool.norm_ppf(0.8)
        limit = (za + zb) ** 2 * (1 / (mu * 1.5) + phi) / lfc ** 2
        ns = [tool.cells_needed(lfc, mu, phi, ratio=r) for r in (1, 2, 8, 1e6)]
        self.assertTrue(all(a > b for a, b in zip(ns, ns[1:])))
        self.assertAlmostEqual(ns[-1], limit, delta=1.0)

    def test_formula_matches_simulation_over_seeds(self):
        lfc = math.log(1.5)
        for seed in range(3):
            rng = np.random.default_rng(seed)
            for mu, n in ((0.5, 150), (2.0, 60)):
                sim = tool.simulated_power(rng, n, lfc, mu, 0.2, reps=1500)
                self.assertAlmostEqual(sim, tool.power(n, lfc, mu, 0.2), delta=0.05)
            null = tool.simulated_power(rng, 200, 0.0, 1.0, 0.2, reps=1500)
            self.assertLess(abs(null - 0.05), 0.025)

    def test_negative_binomial_moments(self):
        rng = np.random.default_rng(4)
        x = tool.rnbinom(rng, 3.0, 0.4, 200000)
        self.assertAlmostEqual(x.mean(), 3.0, delta=0.03)
        self.assertAlmostEqual(x.var(), 3.0 + 0.4 * 9.0, delta=0.15)


if __name__ == "__main__":
    unittest.main()
