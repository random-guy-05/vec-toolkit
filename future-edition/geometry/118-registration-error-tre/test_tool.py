import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _rot(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] = -q[:, 0]
    return q


class TestTRE(unittest.TestCase):
    def test_kabsch_exact_noise_free(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            P = rng.normal(0, 100, (5, 3))
            R = _rot(rng)
            t = rng.normal(0, 50, 3)
            Rh, th = tool.kabsch(P, P @ R.T + t)
            self.assertTrue(np.allclose(Rh, R, atol=1e-10))
            self.assertTrue(np.allclose(th, t, atol=1e-8))

    def test_fre_formula_monte_carlo(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            N = int(rng.integers(4, 12))
            F = rng.normal(0, 100, (N, 3))
            sigma = 3.0
            fre2, _ = tool.simulate(F, F[:1], sigma, 3000, rng)
            self.assertAlmostEqual(fre2.mean() / tool.predicted_fre2(N, 3 * sigma ** 2), 1.0, delta=0.05)

    def test_tre_formula_monte_carlo(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            F = rng.normal(0, 1, (8, 3)) * np.array([150.0, 80.0, 40.0])
            T = rng.normal(0, 200, (30, 3))
            sigma = 2.0
            _, tre2 = tool.simulate(F, T, sigma, 3000, rng)
            ratio = tre2.mean(0) / tool.predicted_tre2(F, T, 3 * sigma ** 2)
            self.assertLess(np.max(np.abs(ratio - 1)), 0.12)
            self.assertAlmostEqual(ratio.mean(), 1.0, delta=0.04)

    def test_tre_at_centroid_is_fle_over_n(self):
        rng = np.random.default_rng(1)
        F = rng.normal(0, 100, (7, 3))
        self.assertAlmostEqual(float(tool.predicted_tre2(F, F.mean(0), 12.0)[0]), 12.0 / 7, places=10)

    def test_tre_formula_frame_invariant(self):
        rng = np.random.default_rng(2)
        F = rng.normal(0, 100, (6, 3))
        T = rng.normal(0, 150, (10, 3))
        R, t = _rot(rng), rng.normal(0, 100, 3)
        a = tool.predicted_tre2(F, T, 5.0)
        b = tool.predicted_tre2(F @ R.T + t, T @ R.T + t, 5.0)
        self.assertTrue(np.allclose(a, b, rtol=1e-10))

    def test_fre_and_tre_uncorrelated(self):
        cs = []
        for seed in range(4):
            rng = np.random.default_rng(seed)
            F = rng.normal(0, 100, (6, 3))
            fre2, tre2 = tool.simulate(F, np.array([[400.0, 0, 0]]), 4.0, 2500, rng)
            cs.append(np.corrcoef(fre2, tre2[:, 0])[0, 1])
        self.assertLess(np.max(np.abs(cs)), 0.08)

    def test_more_landmarks_raise_fre_and_lower_tre(self):
        rng = np.random.default_rng(3)
        T = rng.normal(0, 100, (20, 3))
        fre, tre = [], []
        for N in (4, 32):
            F = rng.normal(0, 120, (N, 3))
            f2, t2 = tool.simulate(F, T, 5.0, 1500, rng)
            fre.append(f2.mean())
            tre.append(t2.mean())
        self.assertGreater(fre[1], fre[0])
        self.assertLess(tre[1], 0.4 * tre[0])

    def test_spread_beats_clustered_far_from_cluster(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            d = tool.landmark_sets(rng)
            far = np.array([[-280.0, 0.0, 0.0]])
            self.assertGreater(tool.predicted_tre2(d["clustered_6"], far, 75.0)[0],
                               10 * tool.predicted_tre2(d["spread_6"], far, 75.0)[0])

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertAlmostEqual(out["designs"]["spread_6"]["tre_mc_over_predicted_mean_ratio"], 1.0, delta=0.06)


if __name__ == "__main__":
    unittest.main()
