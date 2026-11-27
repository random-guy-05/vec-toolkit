import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestEllipsoidSampling(unittest.TestCase):
    def test_ball_closed_forms(self):
        g = np.linspace(0, 1, 2001)
        for seed in range(3):
            rng = np.random.default_rng(seed)
            B = tool.ball_uniform(rng, 20000)
            W = tool.ball_wrong_radius(rng, 20000)
            self.assertAlmostEqual(tool.mean_pair_distance(B, rng), 36 / 35, delta=0.006)
            self.assertAlmostEqual((np.linalg.norm(B, axis=1) < 0.5).mean(), 0.125, delta=0.008)
            self.assertLess(tool.ks_against_cdf(np.linalg.norm(B, axis=1), g, g ** 3), 0.015)
            self.assertAlmostEqual((np.linalg.norm(W, axis=1) < 0.5).mean(), 0.5, delta=0.015)
            self.assertLess(tool.mean_pair_distance(W, rng), 0.8)

    def test_ellipsoid_volume_and_box_rejection(self):
        axes = np.array([200.0, 140.0, 110.0])
        for seed in range(3):
            rng = np.random.default_rng(seed)
            E = tool.ellipsoid_volume_uniform(rng, 20000, axes)
            self.assertTrue(np.all(((E / axes) ** 2).sum(1) <= 1 + 1e-12))
            self.assertAlmostEqual((((E / axes) ** 2).sum(1) < 0.25).mean(), 0.125, delta=0.008)
            X, rate = tool.box_rejection(rng, 20000, axes)
            self.assertAlmostEqual(rate, np.pi / 6, delta=0.01)
            # both correct samplers agree on the x-marginal
            self.assertAlmostEqual(np.abs(X[:, 0]).mean() / np.abs(E[:, 0]).mean(), 1.0, delta=0.02)

    def test_surface_points_lie_on_surface(self):
        rng = np.random.default_rng(0)
        axes = np.array([200.0, 140.0, 110.0])
        S = tool.ellipsoid_surface_uniform(rng, 5000, axes)
        self.assertTrue(np.allclose(((S / axes) ** 2).sum(1), 1.0, atol=1e-12))
        acc = tool.surface_acceptance(tool.unit_sphere(rng, 5000), axes)
        self.assertLessEqual(acc.max(), 1.0 + 1e-12)
        self.assertTrue(np.allclose(tool.surface_acceptance(tool.unit_sphere(rng, 100), [7.0] * 3), 1.0))

    def test_sphere_mean_distance(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            self.assertAlmostEqual(tool.mean_pair_distance(tool.unit_sphere(rng, 20000), rng), 4 / 3, delta=0.006)

    def test_spheroid_area_and_z_distribution(self):
        for seed in range(2):
            rng = np.random.default_rng(seed)
            for a, c in ((60.0, 150.0), (150.0, 50.0), (80.0, 80.0)):
                ax = np.array([a, a, c])
                self.assertAlmostEqual(tool.surface_area_mc(rng, ax, 200000) / tool.spheroid_area(a, c), 1.0, delta=0.003)
                zg, cdf = tool.spheroid_z_cdf(a, c)
                ku = tool.ks_against_cdf(tool.ellipsoid_surface_uniform(rng, 20000, ax)[:, 2], zg, cdf)
                kn = tool.ks_against_cdf(tool.ellipsoid_surface_naive(rng, 20000, ax)[:, 2], zg, cdf)
                self.assertLess(ku, 0.015)
                if a != c:
                    self.assertGreater(kn, 0.03)
                # naive scaling makes z/c uniform (Archimedes), whatever the axes
                g = np.linspace(-1, 1, 2001)
                self.assertLess(tool.ks_against_cdf(tool.ellipsoid_surface_naive(rng, 20000, ax)[:, 2] / c, g, (g + 1) / 2), 0.015)
        self.assertAlmostEqual(tool.spheroid_area(1.0, 1.0), 4 * np.pi)


if __name__ == "__main__":
    unittest.main()
