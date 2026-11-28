import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestSteadyState(unittest.TestCase):
    def test_kinetics_matches_euler(self):
        a, b, g = 3.0, 1.2, 0.5
        u, s, dt = 0.4, 0.7, 1e-4
        for _ in range(int(2.0 / dt)):
            du, ds = a - b * u, b * u - g * s
            u, s = u + dt * du, s + dt * ds
        ue, se = tool.kinetics(a, b, g, 2.0, 0.4, 0.7)
        self.assertAlmostEqual(float(ue), u, places=3)
        self.assertAlmostEqual(float(se), s, places=3)
        # equilibrium: u = alpha / beta, s = alpha / gamma
        ue, se = tool.kinetics(a, b, g, 200.0)
        self.assertAlmostEqual(float(ue), a / b, places=8)
        self.assertAlmostEqual(float(se), a / g, places=8)

    def test_gamma_recovered_when_equilibrium_is_reached(self):
        errs = []
        for seed in range(8):
            rng = np.random.default_rng(seed)
            beta, gamma, alpha = rng.uniform(0.7, 1.5), rng.uniform(0.3, 0.6), 5.0
            settle = 7.0 / min(beta, gamma)
            t, u, s, ds = tool.simulate_gene(alpha, beta, gamma, settle, 2 * settle, 1000, rng)
            gh, off, m = tool.fit_steady_state(u, s)
            errs.append(abs(gh / (gamma / beta) - 1))
        self.assertLess(np.median(errs), 0.1)
        self.assertLess(max(errs), 0.25)

    def test_velocity_sign_follows_induction_and_repression(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            beta, gamma, alpha = 1.0, 0.5, 6.0
            t, u, s, ds = tool.simulate_gene(alpha, beta, gamma, 14.0, 28.0, 1500, rng)
            gh, off, _ = tool.fit_steady_state(u, s)
            v = tool.velocity(u, s, gh, off)
            big = np.abs(ds) > 0.1 * np.abs(ds).max()
            self.assertGreater(np.mean(np.sign(v[big]) == np.sign(ds[big])), 0.9)
            # induction cells have positive mean velocity, repression cells negative
            self.assertGreater(v[t < 3].mean(), 0)
            self.assertLess(v[(t > 14.5) & (t < 17)].mean(), 0)

    def test_exact_line_gives_exact_gamma(self):
        s = np.linspace(0, 5, 200)
        u = 0.7 * s
        g, o, _ = tool.fit_steady_state(u, s, offset=False)
        self.assertAlmostEqual(g, 0.7, places=10)
        g, o, _ = tool.fit_steady_state(u + 0.2, s, offset=True)
        self.assertAlmostEqual(g, 0.7, places=8)
        self.assertAlmostEqual(o, 0.2, places=8)

    def test_scaling_both_counts_leaves_gamma_unchanged(self):
        rng = np.random.default_rng(0)
        t, u, s, ds = tool.simulate_gene(5.0, 1.0, 0.5, 14.0, 28.0, 600, rng)
        g1 = tool.fit_steady_state(u, s)[0]
        g2 = tool.fit_steady_state(3 * u, 3 * s)[0]
        self.assertAlmostEqual(g1, g2, places=8)

if __name__ == "__main__":
    unittest.main()
