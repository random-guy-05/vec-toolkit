import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _ball(rng, n, R=100.0):
    return tool.sample_uniform_shape(rng, n) / tool.AXES * R


class TestDensityMatching(unittest.TestCase):
    def test_knn_density_and_spacing_closed_forms(self):
        R, n = 100.0, 12000
        lam = n / (4 / 3 * np.pi * R ** 3)
        for seed in range(3):
            rng = np.random.default_rng(seed)
            B = _ball(rng, n, R)
            inner = np.linalg.norm(B, axis=1) < 0.6 * R
            self.assertAlmostEqual(tool.knn_density(B[inner], B, 30, True).mean() / lam, 1.0, delta=0.03)
            d = tool.knn_radius(B[inner], B, 1, True).mean()
            self.assertAlmostEqual(d / tool.poisson_mean_nn_distance(lam), 1.0, delta=0.03)

    def test_density_scale_equivariance(self):
        rng = np.random.default_rng(4)
        X = _ball(rng, 800)
        a = tool.knn_density(X, X, 10, True)
        b = tool.knn_density(2.5 * X, 2.5 * X, 10, True)
        self.assertTrue(np.allclose(b, a / 2.5 ** 3, rtol=1e-9))

    def test_thinning_follows_weights(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            pool = _ball(rng, 30000)
            w = 1.0 + (pool[:, 0] > 0)
            Y = tool.thin_to_density(rng, pool, w, 5000)
            self.assertAlmostEqual((Y[:, 0] > 0).mean(), 2 / 3, delta=0.02)

    def test_ratio_weights_cancel_boundary_bias(self):
        for seed in range(3):
            rng = np.random.default_rng(10 + seed)
            n = 1500
            truth = tool.sample_truth(rng, n)
            ref = tool.sample_truth(rng, n)
            uni = tool.diagnostics(tool.sample_uniform_shape(rng, n), truth)
            raw = tool.diagnostics(tool.density_matched_fill(rng, tool.sample_uniform_shape, ref, n, ratio=False), truth)
            rat = tool.diagnostics(tool.density_matched_fill(rng, tool.sample_uniform_shape, ref, n), truth)
            self.assertLess(rat["radial_shell_tv"], uni["radial_shell_tv"])
            self.assertLess(rat["radial_shell_tv"], raw["radial_shell_tv"])
            self.assertLess(raw["outer_shell_share_ratio"], 0.8)  # surface depleted
            self.assertGreater(rat["outer_shell_share_ratio"], 0.8)

    def test_uniform_reference_gives_uniform_fill(self):
        rng = np.random.default_rng(3)
        n = 1500
        ref = tool.sample_uniform_shape(rng, n)
        Y = tool.density_matched_fill(rng, tool.sample_uniform_shape, ref, n)
        d = tool.diagnostics(Y, tool.sample_uniform_shape(rng, 20000))
        self.assertLess(d["radial_shell_tv"], 0.06)


if __name__ == "__main__":
    unittest.main()
