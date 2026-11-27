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
    return q if np.linalg.det(q) > 0 else -q


class TestBoundaryCells(unittest.TestCase):
    def test_half_ball_three_eighths_law(self):
        k = 30
        theory = ((k - 1) * 3 / 8 + 0.5) / k
        for seed in range(3):
            rng = np.random.default_rng(seed)
            H = rng.uniform([-1, -1, 0], [1, 1, 1], (30000, 3)) * 100.0
            Q = np.column_stack([rng.uniform(-40, 40, (400, 2)), np.zeros(400)])
            v = tool.centroid_offset(Q, H, k)
            self.assertAlmostEqual(v[:, 2].mean(), theory, delta=0.015)
            self.assertLess(np.abs(v[:, :2].mean(0)).max(), 0.02)

    def test_interior_offset_is_noise(self):
        k = 30
        for seed in range(3):
            rng = np.random.default_rng(seed)
            H = rng.uniform(-100, 100, (30000, 3))
            deep = H[(np.abs(H) < 40).all(1)][:400]
            v = tool.centroid_offset(deep, H, k, exclude_self=True)
            self.assertLess(np.abs(v.mean(0)).max(), 0.02)
            self.assertAlmostEqual((v ** 2).sum(1).mean() * k, 0.6, delta=0.08)

    def test_score_similarity_invariant(self):
        rng = np.random.default_rng(3)
        X, _ = tool.ellipsoid_shape(rng, 1200)
        Y = 1.7 * X @ _rot(rng).T + rng.normal(0, 100, 3)
        self.assertTrue(np.allclose(tool.boundary_score(X), tool.boundary_score(Y), atol=1e-8))

    def test_ellipsoid_distance_closed_forms(self):
        axes = np.array([200.0, 140.0, 110.0])
        pts = np.array([[0, 0, 0], [0, 0, 60.0], [0, 100.0, 0], [150.0, 0, 0]])
        d = tool.ellipsoid_surface_distance(pts, axes)
        self.assertAlmostEqual(d[0], 110.0, places=6)
        self.assertAlmostEqual(d[1], 50.0, places=6)
        self.assertAlmostEqual(d[2], 40.0, places=6)
        self.assertAlmostEqual(d[3], 50.0, places=6)
        # brute force on a dense surface sample for random interior points
        rng = np.random.default_rng(1)
        u = rng.normal(size=(200000, 3))
        surf = u / np.linalg.norm(u, axis=1, keepdims=True) * axes
        Q = rng.uniform(-0.6, 0.6, (20, 3)) * axes
        bf = np.sqrt(((Q[:, None, :] - surf[None]) ** 2).sum(-1)).min(1)
        self.assertTrue(np.all(tool.ellipsoid_surface_distance(Q, axes) <= bf + 1e-9))
        self.assertTrue(np.allclose(tool.ellipsoid_surface_distance(Q, axes), bf, atol=1.5))
        rng = np.random.default_rng(0)
        S = rng.normal(size=(500, 3))
        S *= (rng.random(500) * 90 / np.linalg.norm(S, axis=1))[:, None]
        self.assertTrue(np.allclose(tool.ellipsoid_surface_distance(S, [100.0] * 3),
                                    100 - np.linalg.norm(S, axis=1), atol=1e-6))

    def test_offset_beats_mahalanobis_on_bent_tube(self):
        for seed in range(3):
            rng = np.random.default_rng(10 + seed)
            Xe, de = tool.ellipsoid_shape(rng, 2500)
            Xt, dt = tool.bent_tube_shape(rng, 2500)
            e, t = tool.evaluate(Xe, de), tool.evaluate(Xt, dt)
            self.assertGreater(e["top_m_f1"]["centroid_offset"], 0.75)
            self.assertGreater(t["top_m_f1"]["centroid_offset"] - t["top_m_f1"]["mahalanobis_radius"], 0.15)
            self.assertGreater(t["hop_depth_spearman_vs_true_depth"], 0.6)
            self.assertGreater(t["score_mean"]["boundary"], 2 * t["score_mean"]["deep_interior"])

    def test_hop_depth_zero_on_boundary(self):
        rng = np.random.default_rng(1)
        X, _ = tool.ellipsoid_shape(rng, 800)
        b = tool.boundary_score(X) > 0.25
        d = tool.hop_depth(X, b)
        self.assertTrue(np.all(d[b] == 0))
        self.assertTrue(np.all(d[~b] >= 1))


if __name__ == "__main__":
    unittest.main()
