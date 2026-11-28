import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _rhs(x, y, a, n, beta=0.0):
    return a * (1 + beta) / (1 + y ** n) - x, a / (1 + x ** n) - y


class TestToggle(unittest.TestCase):
    def test_fixed_point_count_changes_at_critical_a(self):
        for n in (2.0, 3.0, 4.0):
            ac = tool.critical_strength(n)
            below = tool.fixed_points(ac * 0.9, n)
            above = tool.fixed_points(ac * 1.2, n)
            self.assertEqual(len(below), 1)
            self.assertTrue(below[0][2])
            self.assertEqual(len(above), 3)
            self.assertEqual(sum(p[2] for p in above), 2)

    def test_critical_values_closed_form(self):
        self.assertAlmostEqual(tool.critical_strength(2.0), 2.0, places=12)
        self.assertAlmostEqual(tool.critical_strength(3.0), 0.5 ** (1 / 3) * 1.5, places=12)

    def test_fixed_points_are_zeros_of_rhs_and_symmetric_root(self):
        for a in (2.5, 3.0, 6.0):
            pts = tool.fixed_points(a, 2.0)
            for x, y, _ in pts:
                dx, dy = _rhs(x, y, a, 2.0)
                self.assertLess(max(abs(dx), abs(dy)), 1e-9)
            xs = tool.symmetric_fixed_point(a, 2.0)
            self.assertAlmostEqual(xs * (1 + xs ** 2), a, places=10)
            self.assertTrue(any(abs(x - xs) < 1e-6 and abs(y - xs) < 1e-6 and not s for x, y, s in pts))   # saddle
            # stable states are mirror images
            st = sorted((x, y) for x, y, s in pts if s)
            self.assertAlmostEqual(st[0][0], st[1][1], places=8)

    def test_stable_states_attract_deterministic_flow(self):
        rng = np.random.default_rng(0)
        a, n = 3.0, 2.0
        stable = [(x, y) for x, y, s in tool.fixed_points(a, n) if s]
        for _ in range(20):
            x, y = rng.uniform(0, 3, 2)
            for _ in range(10000):
                dx, dy = _rhs(x, y, a, n)
                x, y = x + 0.02 * dx, y + 0.02 * dy
            d = min(np.hypot(x - sx, y - sy) for sx, sy in stable)
            self.assertLess(d, 1e-4)

    def test_symmetric_noise_gives_even_fate_split(self):
        for seed in range(4):
            x, y = tool.simulate_cells(3.0, 2.0, 0.0, 0.25, 600, 40.0, 0.02, np.random.default_rng(seed))
            f = (x > y).mean()
            self.assertLess(abs(f - 0.5), 4 * np.sqrt(0.25 / 600))
            self.assertGreater(np.abs(x - y).mean(), 1.5)          # cells have committed

    def test_bias_shifts_fate_monotonically_and_no_noise_stays_put(self):
        fr = []
        for beta in (-0.15, -0.05, 0.0, 0.05, 0.15):
            x, y = tool.simulate_cells(3.0, 2.0, beta, 0.25, 600, 40.0, 0.02, np.random.default_rng(1))
            fr.append((x > y).mean())
        self.assertTrue(np.all(np.diff(fr) > 0))
        x, y = tool.simulate_cells(3.0, 2.0, 0.0, 0.0, 10, 40.0, 0.02, np.random.default_rng(0))
        self.assertTrue(np.allclose(x, y, atol=1e-6))              # exactly on the saddle's stable manifold

    def test_monostable_cells_do_not_commit_and_switching_grows_with_noise(self):
        x, y = tool.simulate_cells(1.5, 2.0, 0.0, 0.25, 400, 40.0, 0.02, np.random.default_rng(2))
        self.assertLess(np.abs(x - y).mean(), 0.6)
        stable = [p for p in tool.fixed_points(3.0, 2.0) if p[2]]
        xh = max(stable, key=lambda p: p[0])
        sw = []
        for sigma in (0.1, 0.3, 0.5):
            x, y = tool.simulate_cells(3.0, 2.0, 0.0, sigma, 300, 80.0, 0.02, np.random.default_rng(3), start=(xh[0], xh[1]))
            sw.append((y > x).mean())
        self.assertLess(sw[0], 0.05)
        self.assertTrue(sw[0] <= sw[1] < sw[2])


if __name__ == "__main__":
    unittest.main()
