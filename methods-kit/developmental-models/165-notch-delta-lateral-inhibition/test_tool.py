import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("devmodels_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestLateralInhibition(unittest.TestCase):
    def test_lattice_is_symmetric_with_six_distinct_neighbours(self):
        nb = tool.hex_neighbors(12, 10)
        for i in range(len(nb)):
            self.assertEqual(len(set(nb[i])), 6)
            self.assertNotIn(i, nb[i])
            for j in nb[i]:
                self.assertIn(i, nb[j])
        W = tool.neighbor_average_matrix(nb)
        self.assertTrue(np.allclose(W.sum(1), 1.0))
        ev = np.linalg.eigvalsh(W)
        self.assertAlmostEqual(ev.max(), 1.0, places=10)
        self.assertAlmostEqual(ev.min(), -0.5, delta=1e-9)       # 12 columns: the K-point mode fits
        with self.assertRaises(ValueError):
            tool.hex_neighbors(6, 5)

    def test_fixed_point_and_slopes(self):
        for a, b, k, h in ((0.01, 100.0, 2, 2), (0.05, 30.0, 3, 2), (0.01, 500.0, 2, 3)):
            N, D = tool.uniform_state(a, b, k, h)
            self.assertAlmostEqual(N, tool.F(D, a, k), places=12)
            self.assertAlmostEqual(D, tool.G(N, b, h), places=12)
            dF, dG = tool.slopes(a, b, k, h)
            e = 1e-6
            self.assertAlmostEqual(dF, (tool.F(D + e, a, k) - tool.F(D - e, a, k)) / (2 * e), places=5)
            self.assertAlmostEqual(dG, (tool.G(N + e, b, h) - tool.G(N - e, b, h)) / (2 * e), places=4)

    def test_pattern_appears_exactly_when_gain_exceeds_threshold(self):
        nb = tool.hex_neighbors(12, 12)
        a, k, h = 0.01, 2, 2
        for seed in range(3):
            for b, expect in ((3.0, False), (30.0, False), (100.0, True), (300.0, True)):
                gain = tool.loop_gain(a, b, k, h)
                self.assertEqual(tool.predicted_unstable(a, b, k, h), gain > 2.0)
                N, D = tool.simulate(nb, a, b, k, h, 1.0, 200.0, 0.05, np.random.default_rng(seed))
                self.assertEqual(D.max() / D.min() > 2.0, expect, msg="b=%g seed=%d" % (b, seed))

    def test_salt_and_pepper_properties(self):
        nb = tool.hex_neighbors(12, 12)
        for seed in range(4):
            N, D = tool.simulate(nb, 0.01, 100.0, 2, 2, 1.0, 200.0, 0.05, np.random.default_rng(seed))
            st = tool.pattern_stats(nb, D)
            self.assertEqual(st["adjacent_high_pair_fraction"], 0.0)          # high-Delta cells are never neighbours
            self.assertTrue(0.2 < st["fraction_high_delta"] <= 1 / 3 + 1e-9)     # at most 1 in 3 on a hexagonal lattice
            high = D > 0.5 * (D.max() + D.min())
            self.assertTrue(np.all(N[high] < 0.1) and np.all(N[~high] > 0.5))    # Notch is high where Delta is low
            self.assertTrue(np.all(D[nb][high].mean(1) < 0.1))

    def test_growth_rate_of_unstable_mode_matches_linear_theory(self):
        nb = tool.hex_neighbors(12, 12)
        W = tool.neighbor_average_matrix(nb)
        ev, vec = np.linalg.eigh((W + W.T) / 2)
        mu, v = ev[0], vec[:, 0]
        a, b, k, h, nu = 0.01, 100.0, 2, 2, 1.0
        N0, D0 = tool.uniform_state(a, b, k, h)
        dt, eps = 0.01, 1e-9
        N, D = np.full(len(nb), N0), D0 + eps * v
        proj = []
        for step in range(1, 1501):
            mD = D[nb].mean(1)
            N = N + dt * (tool.F(mD, a, k) - N)
            D = D + dt * nu * (tool.G(N, b, h) - D)
            if step in (500, 1500):
                proj.append(np.dot(D - D0, v))
        rate = np.log(proj[1] / proj[0]) / 10.0
        self.assertAlmostEqual(rate / tool.linear_growth_rate(a, b, k, h, nu, mu), 1.0, delta=0.03)

    def test_demo_runs(self):
        self.assertEqual(tool.run_demo(1)["item"], "165-notch-delta-lateral-inhibition")


if __name__ == "__main__":
    unittest.main()
