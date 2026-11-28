import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("spatial_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestRipley(unittest.TestCase):
    def test_circle_fraction_known_values(self):
        f = tool.circle_fraction_inside
        self.assertAlmostEqual(float(f(5, 5, 1, 10, 10)), 1.0, places=12)
        self.assertAlmostEqual(float(f(0, 5, 1, 10, 10)), 0.5, places=12)      # on an edge
        self.assertAlmostEqual(float(f(0, 0, 1, 10, 10)), 0.25, places=12)     # in a corner
        self.assertAlmostEqual(float(f(1, 5, 1, 10, 10)), 1.0, places=12)      # tangent to an edge

    def test_circle_fraction_monte_carlo(self):
        rng = np.random.default_rng(0)
        th = rng.random(200000) * 2 * np.pi
        for (x, y, d) in [(0.3, 0.4, 0.5), (0.2, 0.9, 0.45), (0.5, 0.05, 0.3), (0.9, 0.1, 0.45)]:
            px, py = x + d * np.cos(th), y + d * np.sin(th)
            mc = np.mean((px >= 0) & (px <= 1) & (py >= 0) & (py <= 1))
            self.assertAlmostEqual(mc, float(tool.circle_fraction_inside(x, y, d, 1.0, 1.0)), delta=0.004)

    def test_corrected_k_unbiased_for_csr_naive_is_low(self):
        win = (1.5, 1.0)
        r = np.array([0.1, 0.2, 0.25])
        for seed in range(3):
            rng = np.random.default_rng(seed)
            kc, kn = [], []
            for _ in range(120):
                X = tool.csr(120, win, rng)
                kc.append(tool.ripley_k(X, win, r) / (np.pi * r ** 2))
                kn.append(tool.ripley_k(X, win, r, edge_correction=False) / (np.pi * r ** 2))
            kc, kn = np.mean(kc, 0), np.mean(kn, 0)
            self.assertTrue(np.all(np.abs(kc - 1) < 0.04), kc)
            self.assertTrue(np.all(kn < kc - 0.05), (kn, kc))
            self.assertTrue(kn[2] < kn[0])          # bias grows with r

    def test_matches_loop_reference(self):
        rng = np.random.default_rng(3)
        X = tool.csr(40, (1.0, 1.0), rng)
        r = np.array([0.1, 0.3])
        tot = np.zeros(2)
        for i in range(40):
            for j in range(40):
                if i != j:
                    d = np.linalg.norm(X[i] - X[j])
                    w = 1.0 / float(tool.circle_fraction_inside(X[i, 0], X[i, 1], d, 1.0, 1.0))
                    tot += w * (d <= r)
        self.assertTrue(np.allclose(tool.ripley_k(X, (1.0, 1.0), r), tot / (40 * 39)))

    def test_thomas_closed_form(self):
        win, kappa, mu, sigma = (1.5, 1.0), 25.0, 6.0, 0.03
        r = np.array([0.03, 0.06, 0.1])
        rng = np.random.default_rng(11)
        Ks = np.mean([tool.ripley_k(tool.thomas(kappa, mu, sigma, win, rng), win, r) for _ in range(60)], axis=0)
        self.assertTrue(np.allclose(Ks, tool.thomas_k(r, kappa, sigma), rtol=0.12), (Ks, tool.thomas_k(r, kappa, sigma)))

    def test_hard_core_has_zero_k_below_dmin(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.hard_core(150, 0.04, (1.0, 1.0), rng)
            k = tool.ripley_k(X, (1.0, 1.0), np.array([0.02, 0.039, 0.1]))
            self.assertEqual(k[0], 0.0)
            self.assertEqual(k[1], 0.0)
            self.assertLess(k[2], np.pi * 0.1 ** 2)

    def test_envelope_detects_clustering_and_regularity(self):
        win, r = (1.5, 1.0), np.linspace(0.02, 0.2, 6)
        for seed in range(3):
            rng = np.random.default_rng(100 + seed)
            pc = tool.envelope_test(tool.thomas(25.0, 6.0, 0.03, win, rng), win, r, 99, rng)
            self.assertLessEqual(pc["p"], 0.02)
            self.assertGreater(pc["obs"].max(), pc["hi"].max() * 0.99)
            pr = tool.envelope_test(tool.hard_core(150, 0.05, win, rng), win, r, 99, rng)
            self.assertLessEqual(pr["p"], 0.02)

    def test_type_one_error_under_csr(self):
        win, r = (1.0, 1.0), np.linspace(0.02, 0.2, 5)
        rng = np.random.default_rng(5)
        ps = [tool.envelope_test(tool.csr(80, win, rng), win, r, 19, rng)["p"] for _ in range(60)]
        self.assertLessEqual(np.mean(np.array(ps) <= 0.05), 0.2)
        self.assertGreaterEqual(min(ps), 1 / 20 - 1e-12)         # the +1 rule: p cannot be below 1/(m+1)

    def test_range_guard(self):
        with self.assertRaises(ValueError):
            tool.ripley_k(np.random.default_rng(0).random((10, 2)), (1.0, 1.0), np.array([0.6]))


if __name__ == "__main__":
    unittest.main()
