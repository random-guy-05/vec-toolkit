import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestLocalStrain(unittest.TestCase):
    def test_affine_map_gives_constant_exact_F(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 400)
            A = np.eye(3) + 0.3 * rng.normal(size=(3, 3))
            Y = X @ A.T + rng.normal(0, 50, 3)
            F = tool.local_deformation_gradient(X, Y, k=12)
            self.assertTrue(np.allclose(F, A[None], atol=1e-8))
            self.assertTrue(np.allclose(tool.global_affine(X, Y), A, atol=1e-8))

    def test_rigid_motion_has_zero_strain(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 300)
            R = tool.random_rotation(rng)
            s = tool.strain_summary(tool.local_deformation_gradient(X, X @ R.T, k=10))
            self.assertTrue(np.allclose(s["stretches"], 1.0, atol=1e-8))
            self.assertTrue(np.allclose(s["logJ"], 0.0, atol=1e-8))
            self.assertTrue(np.allclose(s["green_lagrange"], 0.0, atol=1e-8))
            ang = np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
            self.assertTrue(np.allclose(s["rotation_deg"], ang, atol=1e-5))

    def test_polar_decomposition_reconstructs(self):
        rng = np.random.default_rng(5)
        F = np.eye(3) + 0.4 * rng.normal(size=(50, 3, 3))
        R, S, V = tool.polar_decompose(F)
        U = V @ (S[:, :, None] * np.swapaxes(V, 1, 2))
        self.assertTrue(np.allclose(R @ U, F, atol=1e-10))
        self.assertTrue(np.allclose(np.linalg.det(R), 1.0, atol=1e-10))
        self.assertTrue(np.allclose(np.prod(S, axis=1), np.linalg.det(F), atol=1e-10))

    def test_mirror_shows_negative_J(self):
        rng = np.random.default_rng(1)
        X = tool.ellipsoid_cloud(rng, 300)
        Y = X * np.array([-1.0, 1.0, 1.0])
        s = tool.strain_summary(tool.local_deformation_gradient(X, Y, k=10))
        self.assertTrue(np.allclose(s["J"], -1.0, atol=1e-8))
        self.assertTrue(np.all(s["stretches"][:, 2] < 0))

    def test_regional_growth_truth_is_analytic_gradient(self):
        rng = np.random.default_rng(2)
        X = tool.ellipsoid_cloud(rng, 50)
        _, F = tool.regional_growth_map(X)
        eps = 1e-4
        for a in range(3):
            d = np.zeros(3)
            d[a] = eps
            fd = (tool.regional_growth_map(X + d)[0] - tool.regional_growth_map(X - d)[0]) / (2 * eps)
            self.assertTrue(np.allclose(F[:, :, a], fd, atol=1e-6))

    def test_local_field_recovers_regional_growth_and_beats_global(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 1500)
            Y, Ft = tool.regional_growth_map(X)
            Y = Y + rng.normal(0, 2.0, Y.shape)
            est = tool.strain_summary(tool.local_deformation_gradient(X, Y, k=32))
            true = tool.strain_summary(Ft)
            self.assertGreater(np.corrcoef(est["logJ"], true["logJ"])[0, 1], 0.95)
            gJ = np.log(np.linalg.det(tool.global_affine(X, Y)))
            vent = X[:, 0] > 60
            # the global fit sits between the regions; the local field does not
            self.assertLess(abs(np.mean(est["logJ"][vent]) - np.mean(true["logJ"][vent])), 0.03)
            self.assertGreater(np.mean(true["logJ"][vent]) - gJ, 0.2)

    def test_small_k_is_noisier_in_the_interior(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 1500)
            Y, Ft = tool.regional_growth_map(X)
            Y = Y + rng.normal(0, 2.0, Y.shape)
            tl = tool.strain_summary(Ft)["logJ"]
            inner = np.abs(X[:, 0]) > 100
            errs = [np.nanmedian(np.abs(tool.strain_summary(tool.local_deformation_gradient(X, Y, k=k))["logJ"] - tl)[inner])
                    for k in (8, 64)]
            self.assertGreater(errs[0], 2 * errs[1])

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertGreater(out["fold_detection"]["frac_folded_within_40um_of_centre"], 0.3)
        self.assertEqual(out["fold_detection"]["clean_field_frac_J_le_0"], 0.0)


if __name__ == "__main__":
    unittest.main()
