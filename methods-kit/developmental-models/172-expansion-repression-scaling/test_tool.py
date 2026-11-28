import importlib.util
import math
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("devmodels_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestExpansionRepression(unittest.TestCase):
    def test_without_expander_matches_cosh_steady_state(self):
        p = dict(tool.DEFAULTS)
        for L in (4.0, 9.0):
            r = tool.simulate(L, p, expander=False, n=200, dt=0.2)
            exact = p["M0"] * np.cosh(L - r["x"]) / np.cosh(L)       # lambda = sqrt(D/k) = 1
            self.assertTrue(r["converged"])
            self.assertLess(np.max(np.abs(r["M"] - exact)), 2e-4)

    def test_readout_fraction_scales_with_expander_only(self):
        runs = [(L, tool.simulate(L, None, True), tool.simulate(L, None, False)) for L in (6.0, 12.0, 24.0)]
        for theta_r in (0.2, 0.3, 0.5):
            on, off = [], []
            for L, a, b in runs:
                on.append(tool.threshold_position(a["x"], a["M"], theta_r) / L)
                off.append(tool.threshold_position(b["x"], b["M"], theta_r) / L)
            self.assertLess(np.ptp(on), 0.02)
            self.assertGreater(np.ptp(off), 0.05)
            ideal = tool.ideal_fraction(1.0, tool.DEFAULTS["theta"], theta_r)
            self.assertLess(max(abs(f - ideal) for f in on), 0.03)

    def test_integral_feedback_pins_far_end_near_theta(self):
        for L in (8.0, 16.0, 32.0):
            r = tool.simulate(L, None, True)
            self.assertTrue(r["converged"])
            self.assertAlmostEqual(r["M"][-1] / tool.DEFAULTS["theta"], 1.0, delta=0.15)
            lam = tool.effective_lambda(r)
            self.assertAlmostEqual(L / lam, math.acosh(1.0 / tool.DEFAULTS["theta"]), delta=0.25)

    def test_steady_state_independent_of_initial_expander(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            L = rng.uniform(8, 20)
            ref = tool.simulate(L, None, True)["M"]
            alt = tool.simulate(L, None, True, E_init=rng.uniform(0, 60))["M"]
            self.assertLess(np.max(np.abs(ref - alt)), 1e-4)

    def test_leaky_expander_degrades_scaling_monotonically(self):
        gaps = []
        for dE in (3e-4, 3e-3, 3e-2):
            p = dict(tool.DEFAULTS, delta_E=dE)
            f = [tool.threshold_position(r["x"], r["M"], 0.3) / L
                 for L, r in ((L, tool.simulate(L, p, True)) for L in (10.0, 30.0))]
            gaps.append(abs(f[1] - f[0]))
        self.assertTrue(gaps[0] < gaps[1] < gaps[2])

    def test_minimum_length(self):
        self.assertAlmostEqual(tool.minimum_scaling_length(), math.acosh(20.0), places=12)

    def test_demo_runs(self):
        self.assertEqual(tool.run_demo(1)["item"], "172-expansion-repression-scaling")


if __name__ == "__main__":
    unittest.main()
