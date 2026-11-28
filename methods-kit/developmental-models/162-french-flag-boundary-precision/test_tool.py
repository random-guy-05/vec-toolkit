import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("devmodels_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestFrenchFlag(unittest.TestCase):
    def test_noiseless_boundaries_and_domain_sizes(self):
        rng = np.random.default_rng(0)
        f = tool.simulate_embryos(rng, 1, 400, 0.0025, 0.25, [0.5, 0.15])[0]
        for th, k in ((0.5, 0), (0.15, 1)):
            xb = tool.boundary_position(1.0, th, 0.25)
            self.assertAlmostEqual(0.0025 * (f <= k).sum(), xb, delta=0.0026)
        self.assertTrue(np.all(np.diff(f) >= 0))                # monotone: blue, white, red

    def test_amplitude_noise_gives_boundary_sd_lambda_times_sd(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            lam, sd = rng.uniform(0.1, 0.5), rng.uniform(0.1, 0.4)
            c0 = np.exp(sd * rng.standard_normal(20000))
            xb = tool.boundary_position(c0, 0.3, lam)
            self.assertAlmostEqual(xb.std() / (lam * sd), 1.0, delta=0.03)
            # independent of the threshold: only the mean moves
            xb2 = tool.boundary_position(c0, 0.05, lam)
            self.assertAlmostEqual(xb2.std(), xb.std(), places=10)
            self.assertAlmostEqual(xb2.mean() - xb.mean(), lam * np.log(0.3 / 0.05), places=10)

    def test_simulated_amplitude_noise_matches_in_cell_units(self):
        rng = np.random.default_rng(3)
        lam, sd, dx = 0.3, 0.3, 0.001                  # fine cells: boundary is nearly continuous
        fates = tool.simulate_embryos(rng, 3000, 1000, dx, lam, [0.5], sd_amp=sd)
        est = tool.boundary_estimates(fates, dx)
        # the exact boundary is clipped at the tissue ends; use embryos inside
        self.assertAlmostEqual(est.std() / (lam * sd), 1.0, delta=0.06)

    def test_ragged_zone_follows_normal_cdf(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            lam, s, dx = 0.2, 0.25, 0.005
            fates = tool.simulate_embryos(rng, 4000, 200, dx, lam, [0.4], sd_local=s)
            x = (np.arange(200) + 0.5) * dx
            xb = tool.boundary_position(1.0, 0.4, lam)
            prof = tool.ragged_profile(fates, dx)
            pred = tool.expected_ragged_fraction(x, xb, lam, s)
            self.assertLess(np.max(np.abs(prof - pred)), 0.03)
            i = np.argmin(np.abs(x - xb))
            self.assertAlmostEqual(prof[i], 0.5, delta=0.03)

    def test_precision_in_cells_scales_with_lambda(self):
        # a steeper gradient (smaller lambda) places the boundary more precisely
        sds = []
        for lam in (0.1, 0.2, 0.4):
            rng = np.random.default_rng(1)
            fates = tool.simulate_embryos(rng, 3000, 300, 0.003, lam, [0.4], sd_amp=0.2)
            sds.append(tool.boundary_estimates(fates, 0.003).std())
        self.assertLess(sds[0], sds[1])
        self.assertLess(sds[1], sds[2])
        self.assertAlmostEqual(sds[2] / sds[0], 4.0, delta=0.4)

    def test_boundary_count_precision_beats_single_cell_reading(self):
        # counting cells averages the local noise: sd(boundary) ~ sqrt(dx lam s / sqrt(pi)) << lam s
        rng = np.random.default_rng(5)
        lam, s, dx = 0.3, 0.3, 0.004
        fates = tool.simulate_embryos(rng, 3000, 250, dx, lam, [0.4], sd_local=s)
        sd = tool.boundary_estimates(fates, dx).std()
        self.assertAlmostEqual(sd / np.sqrt(dx * lam * s / np.sqrt(np.pi)), 1.0, delta=0.1)
        self.assertLess(sd, 0.5 * lam * s)

    def test_demo_runs(self):
        out = tool.run_demo(2)
        self.assertEqual(out["item"], "162-french-flag-boundary-precision")


if __name__ == "__main__":
    unittest.main()
