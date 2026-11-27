import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestUmeyama(unittest.TestCase):
    def test_exact_recovery_noise_free(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 50)
            R = tool.random_rotation(rng)
            s, t = rng.uniform(0.5, 2.0), rng.normal(0, 100, 3)
            sh, Rh, th = tool.umeyama(X, tool.apply(X, s, R, t))
            self.assertAlmostEqual(sh, s, places=9)
            self.assertTrue(np.allclose(Rh, R, atol=1e-9))
            self.assertTrue(np.allclose(th, t, atol=1e-7))
            self.assertAlmostEqual(np.linalg.det(Rh), 1.0, places=9)

    def test_zero_weight_equals_dropping(self):
        rng = np.random.default_rng(3)
        X = tool.ellipsoid_cloud(rng, 60)
        Y = tool.apply(X, 1.3, tool.random_rotation(rng), np.zeros(3)) + rng.normal(0, 3, (60, 3))
        Y[:5] += 500.0
        w = np.ones(60)
        w[:5] = 0
        a = tool.umeyama(X, Y, w)
        b = tool.umeyama(X[5:], Y[5:])
        self.assertAlmostEqual(a[0], b[0], places=10)
        self.assertTrue(np.allclose(a[1], b[1], atol=1e-10))

    def test_bootstrap_uncertainty_shrinks_with_n(self):
        ratios = []
        for seed in range(3):
            rng = np.random.default_rng(seed)
            R = tool.random_rotation(rng)
            out = []
            for n in (100, 1600):
                X = tool.ellipsoid_cloud(rng, n)
                Y = tool.apply(X, 1.0, R, np.zeros(3)) + rng.normal(0, 10, (n, 3))
                out.append(tool.alignment_report(X, Y, n_boot=80, seed=seed)["boot_rotation_deg_rms"])
            ratios.append(out[0] / out[1])
        # sqrt(16) = 4 expected
        self.assertGreater(np.mean(ratios), 2.5)
        self.assertLess(np.mean(ratios), 6.0)

    def test_robust_beats_plain_with_bad_matches(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 400)
            R = tool.random_rotation(rng)
            Y = tool.apply(X, 1.0, R, np.zeros(3)) + rng.normal(0, 5, (400, 3))
            bad = rng.choice(400, 40, replace=False)
            Y[bad] = rng.uniform(-400, 400, (40, 3))
            _, Rp, _ = tool.umeyama(X, Y)
            _, Rr, _, _ = tool.robust_umeyama(X, Y)
            ep = tool.rotation_angle_deg(Rp @ R.T)
            er = tool.rotation_angle_deg(Rr @ R.T)
            self.assertLess(er, ep)
            self.assertLess(er, 1.0)

    def test_source_noise_attenuates_scale_as_predicted(self):
        ratios = []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 3000)
            R = tool.random_rotation(rng)
            sigma = 50.0
            Xn = X + rng.normal(0, sigma, X.shape)
            s_hat, _, _ = tool.umeyama(Xn, tool.apply(X, 1.5, R, np.zeros(3)))
            Xc = X - X.mean(0)
            V = (Xc ** 2).sum(1).mean()
            ratios.append(s_hat / (1.5 * V / (V + 3 * sigma ** 2)))
            self.assertLess(s_hat, 1.5)
            self.assertAlmostEqual(tool.corrected_scale(s_hat, Xn, sigma), 1.5, delta=0.04)
        self.assertAlmostEqual(np.mean(ratios), 1.0, delta=0.01)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertLess(out["clean_fit"]["rotation_error_deg"], 1.0)


if __name__ == "__main__":
    unittest.main()
