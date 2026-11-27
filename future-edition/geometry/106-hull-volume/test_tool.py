import importlib.util
import os
import unittest
from collections import Counter

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _rot(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    return q if np.linalg.det(q) > 0 else -q


class TestHullVolume(unittest.TestCase):
    def test_tetrahedron_closed_form(self):
        P = np.array([[0, 0, 0], [2, 0, 0], [0, 3, 0], [0, 0, 4]], float)
        F, v = tool.convex_hull(P)
        self.assertAlmostEqual(tool.hull_volume(P, F), 2 * 3 * 4 / 6, places=12)
        self.assertEqual(len(F), 4)

    def test_cube_with_interior_points(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            corners = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)], float)
            P = np.vstack([rng.uniform(0.05, 0.95, (300, 3)), corners]) @ _rot(rng).T
            F, verts = tool.convex_hull(P)
            self.assertAlmostEqual(tool.hull_volume(P, F), 1.0, places=9)
            self.assertEqual(set(verts.tolist()), set(range(300, 308)))

    def test_hull_is_closed_contains_all_points_and_is_invariant(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            P = tool.sample_ball(rng, 1500) * [1.0, 0.7, 0.4]
            F, verts = tool.convex_hull(P)
            N, A = tool._normals(P, F)
            dist = ((P[:, None, :] - A[None]) * N[None]).sum(-1)
            self.assertLess(dist.max(), 1e-7)
            edges = Counter((a, b) for f in F for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])))
            self.assertTrue(all(c == 1 and edges[(b, a)] == 1 for (a, b), c in edges.items()))
            self.assertEqual(len(F), 2 * len(verts) - 4)  # Euler, triangulated sphere
            Q = P @ _rot(rng).T + rng.normal(0, 50, 3)
            F2, _ = tool.convex_hull(Q)
            self.assertAlmostEqual(tool.hull_volume(Q, F2) / tool.hull_volume(P, F), 1.0, places=9)

    def test_efron_correction_removes_shrinkage(self):
        vb = 4 / 3 * np.pi * 100.0 ** 3
        for seed in range(3):
            rng = np.random.default_rng(seed)
            vals = [tool.efron_corrected_volume(tool.sample_ball(rng, 600)) for _ in range(5)]
            raw = np.mean([h for _, h, _ in vals]) / vb
            cor = np.mean([c for c, _, _ in vals]) / vb
            self.assertLess(raw, 0.88)
            self.assertAlmostEqual(cor, 1.0, delta=0.035)

    def test_bent_tube_fools_hull_not_knn(self):
        for seed in range(2):
            rng = np.random.default_rng(seed)
            S, vs = tool.sample_bent_tube(rng, 2000, span_deg=0, length=90.0 * np.radians(270.0))
            B, vb = tool.sample_bent_tube(rng, 2000, span_deg=270.0)
            self.assertAlmostEqual(vs, vb, places=6)
            hs = tool.hull_volume(S, tool.convex_hull(S)[0])
            hb = tool.hull_volume(B, tool.convex_hull(B)[0])
            self.assertGreater(hb / hs, 1.6)
            self.assertAlmostEqual(tool.knn_volume(B) / tool.knn_volume(S), 1.0, delta=0.08)


if __name__ == "__main__":
    unittest.main()
