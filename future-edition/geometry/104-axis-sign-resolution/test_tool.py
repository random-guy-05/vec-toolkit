import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestAxisSign(unittest.TestCase):
    def test_frame_is_proper(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X, ap, dv = tool.egg_embryo(rng, 800, 0.3)
            for m in ("none", "skew", "marker"):
                F, _, _ = tool.oriented_frame(X @ tool.random_rotation(rng).T, m, (ap, dv))
                self.assertAlmostEqual(np.linalg.det(F), 1.0, places=9)
                self.assertTrue(np.allclose(F.T @ F, np.eye(3), atol=1e-9))

    def test_marker_frame_recovered_under_rotation(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X, ap, dv = tool.egg_embryo(rng, 1500, 0.0)  # symmetric shape
            R = tool.random_rotation(rng)
            F, z, amb = tool.oriented_frame(X @ R.T, "marker", (ap, dv))
            self.assertLess(tool.frame_error_deg(F, R), 10.0)
            self.assertFalse(amb)

    def test_skew_sign_follows_reflection(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X, _, _ = tool.egg_embryo(rng, 2000, 0.5)
            mu, _, V = tool.principal_axes(X)
            s1, z1 = tool.skew_signs(X, mu, V)
            # reflect through the plane orthogonal to axis 1: projections on
            # axis 1 negate exactly, the others are unchanged
            v = V[:, 0]
            Xr = X - 2.0 * np.outer((X - mu) @ v, v)
            s2, z2 = tool.skew_signs(Xr, mu, V)
            self.assertEqual(s1[0], -s2[0])
            self.assertAlmostEqual(z1[0], -z2[0], places=9)
            self.assertTrue(np.allclose(z1[1:], z2[1:], atol=1e-9))

    def test_skew_points_to_bulky_end(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X, _, _ = tool.egg_embryo(rng, 2000, 0.6)  # widens toward +x
            F, z, _ = tool.oriented_frame(X, "skew")
            self.assertGreater(F[0, 0], 0.9)
            self.assertGreater(z[0], 3.0)

    def test_skew_z_is_standard_normal_on_symmetric_shape(self):
        zs = []
        for seed in range(60):
            rng = np.random.default_rng(100 + seed)
            X, _, _ = tool.egg_embryo(rng, 800, 0.0)
            mu, _, V = tool.principal_axes(X)
            zs.append(tool.skew_signs(X, mu, V)[1])
        zs = np.array(zs)
        self.assertLess(abs(zs.mean()), 0.35)
        self.assertGreater(zs.std(), 0.7)
        self.assertLess(zs.std(), 1.35)

    def test_skew_works_when_asymmetric_and_flags_when_not(self):
        for seed in range(2):
            rng = np.random.default_rng(seed)
            succ, amb = tool.success_rates(rng, 0.6, n=1200, trials=15)
            self.assertGreaterEqual(succ["skew"], 0.9)
            succ0, amb0 = tool.success_rates(rng, 0.0, n=1200, trials=15)
            self.assertGreaterEqual(amb0["skew"], 0.6)
            self.assertLess(succ0["none"], 0.8)


if __name__ == "__main__":
    unittest.main()
