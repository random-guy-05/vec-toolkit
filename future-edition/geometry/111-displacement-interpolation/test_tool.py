import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestDisplacementInterpolation(unittest.TestCase):
    def test_rotation_power_group_laws(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            k = rng.normal(size=3)
            ang = rng.uniform(0.1, 2.5)
            R = tool.rodrigues(k, ang)
            self.assertTrue(np.allclose(tool.rotation_power(R, 1.0), R, atol=1e-10))
            self.assertTrue(np.allclose(tool.rotation_power(R, 0.0), np.eye(3), atol=1e-12))
            self.assertTrue(np.allclose(tool.rotation_power(R, 0.3) @ tool.rotation_power(R, 0.7), R, atol=1e-10))
            self.assertTrue(np.allclose(tool.rotation_power(R, 0.5) @ tool.rotation_power(R, 0.5), R, atol=1e-10))
            kk, aa = tool.axis_angle(R)
            self.assertAlmostEqual(aa, ang, places=10)
            self.assertAlmostEqual(abs(kk @ (k / np.linalg.norm(k))), 1.0, places=10)

    def test_polar_endpoints_exact_for_any_matches(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, Y = rng.normal(size=(200, 3)) * 50, rng.normal(size=(200, 3)) * 70 + 5
            self.assertTrue(np.allclose(tool.polar_interp(X, Y, 0.0), X, atol=1e-9))
            self.assertTrue(np.allclose(tool.polar_interp(X, Y, 1.0), Y, atol=1e-9))

    def test_polar_exact_on_similarity_path(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X0 = tool.organ(rng, 400)
            X0 -= X0.mean(0)  # rotation origin at the centroid: straight centroid path
            for t in (0.25, 0.5, 0.8):
                A = tool.motion(X0, 0.0, bend=0.0)
                C = tool.motion(X0, 1.0, bend=0.0)
                B = tool.motion(X0, t, bend=0.0)
                self.assertLess(np.abs(tool.polar_interp(A, C, t) - B).max(), 1e-8)

    def test_straight_line_shrink_closed_form(self):
        rng = np.random.default_rng(0)
        k = np.array([0.0, 0.0, 1.0])
        P = np.column_stack([rng.normal(size=(300, 2)) * 40, np.zeros(300)])  # plane normal to axis
        P -= P.mean(0)
        for th in (30.0, 70.0, 120.0):
            Q = P @ tool.rodrigues(k, np.radians(th)).T
            M = tool.linear_interp(P, Q, 0.5)
            ratio = np.linalg.norm(M, axis=1) / np.linalg.norm(P, axis=1)
            self.assertTrue(np.allclose(ratio, np.cos(np.radians(th) / 2), atol=1e-12))
            self.assertTrue(np.allclose(np.linalg.norm(tool.polar_interp(P, Q, 0.5), axis=1),
                                        np.linalg.norm(P, axis=1), atol=1e-8))

    def test_untracked_polar_beats_linear_and_mixture(self):
        for seed in range(2):
            rng = np.random.default_rng(30 + seed)
            n = 250
            A = tool.motion(tool.organ(rng, n), 0.0)
            C = tool.motion(tool.organ(rng, n), 1.0)
            B = tool.motion(tool.organ(rng, n), 0.5)
            s, R, tr, T = tool.ot_similarity_registration(A, C)
            err = np.degrees(tool.axis_angle(R @ tool.rodrigues(tool.AXIS, np.radians(70.0)).T)[1])
            self.assertLess(err, 20.0)
            pol = tool.shape_errors(tool.polar_interp_from_similarity(A, s, R, tr, 0.5, C.mean(0)), B)
            lin = tool.shape_errors(tool.linear_interp(A, T, 0.5), B)
            mix = tool.shape_errors(tool.mixture_interp(rng, A, C, 0.5), B)
            self.assertLess(pol["gyration_rel_err"], lin["gyration_rel_err"])
            self.assertLess(pol["gyration_rel_err"], mix["gyration_rel_err"])
            self.assertLess(lin["rg_ratio"], 0.93)   # corner cutting shrinks
            self.assertGreater(mix["rg_ratio"], 1.03)  # pooling two poses inflates


if __name__ == "__main__":
    unittest.main()
