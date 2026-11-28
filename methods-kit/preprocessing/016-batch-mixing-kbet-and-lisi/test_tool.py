import importlib.util
import math
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestKbetLisi(unittest.TestCase):
    def test_chi2_tail_closed_forms(self):
        for x in (0.01, 0.3, 1.0, 2.5, 4.0, 9.0, 20.0, 60.0):
            self.assertAlmostEqual(tool.chi2_sf(x, 2), math.exp(-x / 2), places=12)
            self.assertAlmostEqual(tool.chi2_sf(x, 1), math.erfc(math.sqrt(x / 2)), places=12)
            self.assertAlmostEqual(tool.chi2_sf(x, 4), math.exp(-x / 2) * (1 + x / 2), places=12)
        self.assertAlmostEqual(tool.chi2_sf(3.841458820694124, 1), 0.05, places=10)

    def test_kbet_statistic_matches_brute_force(self):
        rng = np.random.default_rng(3)
        Z = rng.normal(size=(120, 4))
        batch = rng.integers(0, 3, 120)
        k = 10
        _, p = tool.kbet(Z, batch, k)
        D = ((Z[:, None] - Z[None]) ** 2).sum(2)
        np.fill_diagonal(D, np.inf)
        f = np.bincount(batch, minlength=3) / 120
        for i in range(0, 120, 17):
            nb = np.argsort(D[i])[:k]
            o = np.bincount(batch[nb], minlength=3)
            s = ((o - k * f) ** 2 / (k * f)).sum()
            self.assertAlmostEqual(p[i], tool.chi2_sf(s, 2), places=12)

    def test_kbet_is_near_alpha_for_random_labels(self):
        rates = []
        for seed in range(6):
            Z, batch, _ = tool.simulate(seed)
            rates.append(tool.kbet(Z, np.random.default_rng(seed).permutation(batch), 25)[0])
        self.assertTrue(0.015 < np.mean(rates) < 0.08)

    def test_separated_batches(self):
        for seed in range(3):
            Z, batch, _ = tool.simulate(seed, delta=30.0)
            self.assertEqual(tool.kbet(Z, batch, 25)[0], 1.0)
            self.assertLess(tool.lisi(Z, batch).mean(), 1.0001)

    def test_monotone_in_batch_shift(self):
        for seed in range(3):
            kb, il = [], []
            for delta in (0.0, 1.0, 2.0, 4.0):
                Z, batch, _ = tool.simulate(seed, delta)
                kb.append(tool.kbet(Z, batch, 25)[0])
                il.append(tool.lisi(Z, batch).mean())
            self.assertTrue(all(a < b for a, b in zip(kb, kb[1:])))
            self.assertTrue(all(a > b for a, b in zip(il, il[1:])))

    def test_perplexity_calibration_and_simpson(self):
        rng = np.random.default_rng(0)
        for perp in (5, 15, 30):
            P = tool._perplexity_weights(rng.exponential(1.0, 90), perp)
            self.assertAlmostEqual(-(P * np.log(P)).sum(), math.log(perp), places=4)
        w = np.full(10, 0.1)
        self.assertAlmostEqual(tool.inverse_simpson(w, np.array([0] * 5 + [1] * 3 + [2] * 2), 3), 1 / 0.38)

    def test_lisi_random_labels_approach_inverse_simpson_of_frequencies(self):
        # with labels independent of position, E[LISI] is just below 1 / sum f^2 = 2.63 for f = (.5, .3, .2)
        for seed in range(3):
            rng = np.random.default_rng(seed)
            Z = rng.normal(size=(1500, 5))
            lab = rng.choice(3, 1500, p=[0.5, 0.3, 0.2])
            m = tool.lisi(Z, lab).mean()
            self.assertTrue(2.4 < m < 1 / 0.38)

    def test_scale_and_rotation_invariance(self):
        Z, batch, _ = tool.simulate(1, delta=1.5)
        Q, _ = np.linalg.qr(np.random.default_rng(9).normal(size=(Z.shape[1],) * 2))
        a = tool.lisi(Z, batch)
        b = tool.lisi(7.0 * Z @ Q + 3.0, batch)
        self.assertTrue(np.allclose(a, b, atol=1e-3))
        self.assertTrue(np.allclose(tool.kbet(Z, batch)[1], tool.kbet(7.0 * Z @ Q + 3.0, batch)[1]))

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertIn("batch_shift_sweep", out)


if __name__ == "__main__":
    unittest.main()
