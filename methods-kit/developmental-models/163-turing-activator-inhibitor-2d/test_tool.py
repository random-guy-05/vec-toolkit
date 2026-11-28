import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("devmodels_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestTuring(unittest.TestCase):
    def setUp(self):
        self.a, self.b = 0.1, 0.9
        self.J = tool.jacobian(self.a, self.b)

    def test_conditions_and_critical_ratio(self):
        self.assertTrue(np.all(np.linalg.eigvals(self.J).real < 0))     # stable without diffusion
        dc = tool.critical_diffusion_ratio(self.J)
        self.assertIsNone(tool.unstable_band(self.J, 1.0, 0.95 * dc))
        self.assertIsNotNone(tool.unstable_band(self.J, 1.0, 1.05 * dc))
        self.assertFalse(tool.turing_conditions(self.J, 1.0, 0.95 * dc)["all"])
        self.assertTrue(tool.turing_conditions(self.J, 1.0, 1.05 * dc)["all"])

    def test_band_edges_are_where_growth_changes_sign(self):
        for Dv in (12.0, 20.0, 40.0):
            kmin, kmax, kf = tool.unstable_band(self.J, 1.0, Dv)
            g = tool.growth_rate([kmin ** 2, kmax ** 2, kf ** 2, (0.9 * kmin) ** 2, (1.1 * kmax) ** 2], self.J, 1.0, Dv)
            self.assertAlmostEqual(g[0], 0.0, places=8)
            self.assertAlmostEqual(g[1], 0.0, places=8)
            self.assertGreater(g[2], 0.0)
            self.assertLess(g[3], 0.0)
            self.assertLess(g[4], 0.0)
            self.assertTrue(kmin < kf < kmax)

    def test_single_mode_growth_rate_matches_dispersion_relation(self):
        n, L, Du, Dv = 32, 40.0, 1.0, 20.0
        x = np.arange(n) * L / n
        for m in (2, 3, 4):                                    # k = 2 pi m / L inside the band
            k = 2 * np.pi * m / L
            u0, v0 = tool.steady_state(self.a, self.b)
            eps = 1e-7
            init = (u0 + eps * np.cos(k * x)[:, None] * np.ones(n), v0 * np.ones((n, n)))
            amps = []
            for t_end in (15.0, 25.0):
                u, _ = tool.simulate(self.a, self.b, Du, Dv, L, n, t_end, 0.01, None, init=init)
                amps.append(2 * np.abs(np.fft.fft2(u)[m, 0]) / n ** 2)
            rate = np.log(amps[1] / amps[0]) / 10.0
            self.assertAlmostEqual(rate / tool.growth_rate([k * k], self.J, Du, Dv)[0], 1.0, delta=0.03)

    def test_pattern_wavelength_inside_band_near_linear_prediction(self):
        kmin, kmax, kf = tool.unstable_band(self.J, 1.0, 20.0)
        for seed in range(3):
            rng = np.random.default_rng(seed)
            u, _ = tool.simulate(self.a, self.b, 1.0, 20.0, 40.0, 64, 200.0, 0.05, rng)
            self.assertGreater(u.std() / u.mean(), 0.3)          # a real pattern, not noise
            ks = tool.dominant_wave_number(u, 40.0)
            self.assertTrue(kmin * 0.9 < ks < kmax * 1.1)
            self.assertAlmostEqual(kf / ks, 1.0, delta=0.35)

    def test_no_pattern_below_threshold_diffusion_ratio(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            u, _ = tool.simulate(self.a, self.b, 1.0, 4.0, 40.0, 64, 200.0, 0.05, rng, noise=0.05)
            self.assertLess(u.std() / u.mean(), 1e-3)

    def test_demo_runs(self):
        self.assertEqual(tool.run_demo(1)["item"], "163-turing-activator-inhibitor-2d")


if __name__ == "__main__":
    unittest.main()
