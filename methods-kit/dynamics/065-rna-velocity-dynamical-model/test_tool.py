import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestDynamical(unittest.TestCase):
    def test_kinetics_continuity_and_equilibrium(self):
        u1, s1 = tool.kinetics(4.0, 1.0, 0.5, 3.0)
        u, s = tool.kinetics(4.0, 1.0, 0.5, 0.0, u1, s1)
        self.assertAlmostEqual(float(u), float(u1), places=12)
        self.assertAlmostEqual(float(s), float(s1), places=12)
        u, s = tool.kinetics(0.0, 1.0, 0.5, 100.0, u1, s1)
        self.assertLess(abs(float(u)) + abs(float(s)), 1e-10)

    def test_noise_free_cells_have_zero_loss_and_exact_time(self):
        curve, times = tool.model_curve(5.0, 0.5, 4.0, 6.0, n_grid=400)
        rng = np.random.default_rng(0)
        pick = rng.choice(len(times), 100, replace=False)
        lat, d2 = tool.project(curve[pick], curve, times)
        self.assertLess(d2.max(), 1e-20)
        # the loop self-intersects only near the origin, so check the interior cells
        far = np.linalg.norm(curve[pick], axis=1) > 0.5
        self.assertLess(np.max(np.abs(lat[far] - times[pick][far])), 0.05)

    def test_pattern_search_finds_quadratic_minimum(self):
        f = lambda x: (x[0] - 1.3) ** 2 + 3 * (x[1] + 0.4) ** 2
        x, fx = tool.pattern_search(f, [0.0, 0.0], min_step=1e-5)
        np.testing.assert_allclose(x, [1.3, -0.4], atol=1e-4)

    def test_recovers_planted_rates_and_time(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            alpha, gamma, ton, toff = 5.0, 0.5, 4.0, 6.0
            t, u, s = tool.simulate(alpha, gamma, ton, toff, 300, rng)
            fit = tool.fit_dynamical(u, s)
            self.assertLess(abs(fit["gamma"] / gamma - 1), 0.15)
            self.assertLess(abs(fit["alpha"] / alpha - 1), 0.15)
            self.assertGreater(tool.spearman(fit["latent_time"], t), 0.95)

    def test_beats_steady_state_when_equilibrium_is_not_reached(self):
        wins = 0
        for seed in range(2):
            rng = np.random.default_rng(10 + seed)
            alpha, gamma, ton, toff = 5.0, 0.5, 2.0, 5.0
            t, u, s = tool.simulate(alpha, gamma, ton, toff, 300, rng)
            fit = tool.fit_dynamical(u, s)
            e_dyn = abs(fit["gamma"] / gamma - 1)
            e_ss = abs(tool.steady_state_gamma(u, s) / gamma - 1)
            wins += e_dyn < e_ss
        self.assertEqual(wins, 2)

if __name__ == "__main__":
    unittest.main()
