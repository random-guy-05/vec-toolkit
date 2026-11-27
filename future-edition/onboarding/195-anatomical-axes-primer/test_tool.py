import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

SEEDS = [0, 1, 2, 3, 7]


class TestAxes(unittest.TestCase):
    def test_axes_recovered(self):
        for s in SEEDS:
            r = tool.run(s)
            for axis, v in r["recovered_axes"].items():
                self.assertLess(v["angle_error_deg"], 10, (s, axis))
            self.assertLess(r["uniform_gene_fit_r2"], 0.01)

    def test_rotation_equivariance(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            xyz, genes, _ = tool.make_toy_embryo(rng, n=800)
            Q = tool.random_rotation(rng)
            u1, _ = tool.gradient_axis(genes["ventral_gene"], xyz)
            u2, _ = tool.gradient_axis(genes["ventral_gene"], xyz @ Q.T + 5.0)
            np.testing.assert_allclose(Q @ u1, u2, atol=1e-9)

    def test_frame_is_proper_orthonormal(self):
        rng = np.random.default_rng(0)
        xyz = rng.normal(size=(50, 3))
        c, F = tool.anatomical_coordinates(xyz, np.array([1.0, 0.2, 0]), np.array([0.1, 1.0, 0.3]))
        np.testing.assert_allclose(F.T @ F, np.eye(3), atol=1e-12)
        self.assertAlmostEqual(np.linalg.det(F), 1.0)
        np.testing.assert_allclose(np.linalg.norm(c, axis=1), np.linalg.norm(xyz - xyz.mean(0), axis=1))

    def test_cross_product_is_anatomical_right(self):
        for s in SEEDS:
            r = tool.run(s)
            self.assertTrue(r["posterior_x_ventral_points_away_from_left_gene(=right)"])
            # mirroring the coordinates flips the conclusion
            rng = np.random.default_rng(s)
            xyz, genes, _ = tool.make_toy_embryo(rng, n=1500)
            M = xyz * np.array([1.0, 1.0, -1.0])
            p, _ = tool.gradient_axis(genes["posterior_gradient_gene"], M)
            v, _ = tool.gradient_axis(genes["ventral_gene"], M)
            left, _ = tool.gradient_axis(genes["left_sided_gene"], M)
            _, F = tool.anatomical_coordinates(M, p, v)
            self.assertGreater(np.dot(F[:, 2], left), 0)

    def test_rotation_is_proper(self):
        for s in SEEDS:
            R = tool.random_rotation(np.random.default_rng(s))
            self.assertAlmostEqual(np.linalg.det(R), 1.0)


if __name__ == "__main__":
    unittest.main()
