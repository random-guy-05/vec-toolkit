import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestGPA(unittest.TestCase):
    def test_procrustes_distance_similarity_invariant(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            A = tool.base_shape(rng)
            B = A + rng.normal(0, 10, A.shape)
            d = tool.procrustes_distance(A, B)
            A2 = rng.uniform(0.3, 3) * A @ tool.random_rotation(rng).T + rng.normal(0, 100, 3)
            self.assertAlmostEqual(tool.procrustes_distance(A2, B), d, places=10)
            self.assertAlmostEqual(tool.procrustes_distance(A, A2), 0.0, places=6)

    def test_noise_free_copies_give_true_shape(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            M = tool.base_shape(rng)
            S, _, _ = tool.make_specimens(rng, M, 6, mode_sd=0.0, noise=0.0)
            res = tool.gpa(S)
            self.assertLess(tool.procrustes_distance(res["mean"], M), 1e-6)
            self.assertTrue(np.all(res["distances"] < 1e-6))

    def test_gpa_mean_invariant_to_input_similarities(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            M = tool.base_shape(rng)
            S, _, _ = tool.make_specimens(rng, M, 8)
            a = tool.gpa(S)["mean"]
            S2 = np.array([rng.uniform(0.5, 2) * X @ tool.random_rotation(rng).T + rng.normal(0, 50, 3) for X in S])
            b = tool.gpa(S2)["mean"]
            self.assertLess(tool.procrustes_distance(a, b), 1e-6)

    def test_mirror_is_not_removed(self):
        # proper rotations only: a reflected specimen keeps a large distance
        rng = np.random.default_rng(1)
        M = tool.base_shape(rng)
        self.assertGreater(tool.procrustes_distance(M * np.array([1, 1, -1.0]), M), 0.1)

    def test_objective_non_increasing(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            M = tool.base_shape(rng)
            S, _, _ = tool.make_specimens(rng, M, 12, mode_sd=0.1, noise=8.0)
            h = tool.gpa(S)["history"]
            self.assertTrue(np.all(np.diff(h) <= 1e-12))

    def test_naive_mean_shrinkage_law(self):
        rng = np.random.default_rng(2)
        M = tool.base_shape(rng)
        for deg in (10, 30, 60, 90):   # at 120 deg the mean is ~0 and |noise| dominates
            th = np.radians(deg)
            ratios = []
            for _ in range(3):
                S, _, _ = tool.make_specimens(rng, M, 600, mode_sd=0.0, noise=0.0, theta=th)
                ratios.append(tool.centroid_size(S.mean(0)) / tool.centroid_size(M))
            self.assertAlmostEqual(np.mean(ratios), (1 + 2 * np.cos(th)) / 3, delta=0.02)

    def test_gpa_beats_naive_and_single_specimen(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            M = tool.base_shape(rng)
            S, _, _ = tool.make_specimens(rng, M, 10)
            g = tool.procrustes_distance(tool.gpa(S)["mean"], M)
            self.assertLess(g, tool.procrustes_distance(S.mean(0), M))
            self.assertLess(g, np.median([tool.procrustes_distance(X, M) for X in S]))

    def test_swapped_landmarks_flagged(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            M = tool.base_shape(rng)
            S, _, _ = tool.make_specimens(rng, M, 10)
            S[5, [1, 8]] = S[5, [8, 1]]
            self.assertEqual(int(np.argmax(tool.gpa(S)["distances"])), 5)

    def test_tangent_projection_removes_nuisance(self):
        rng = np.random.default_rng(3)
        m = tool.preshape(tool.base_shape(rng))
        v = tool.tangent_projection(m @ np.array([[0, -1, 0], [1, 0, 0], [0, 0, 0.0]]).T + 0.5 * m + 1.0
                                    + 1e-3 * rng.normal(size=m.shape), m)
        self.assertAlmostEqual(abs(float((v * m).sum())), 0.0, places=10)
        self.assertAlmostEqual(float(np.abs(v.sum(0)).max()), 0.0, places=10)

    def test_type_centroid_landmarks(self):
        X = np.array([[0, 0, 0], [2, 0, 0], [0, 4, 0], [0, 6, 0.0]])
        L = tool.type_centroid_landmarks(X, np.array([1, 1, 2, 2]), (2, 1))
        self.assertTrue(np.allclose(L, [[0, 5, 0], [1, 0, 0]]))

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertEqual(out["swapped_landmark_outlier"]["flagged_specimen_max_distance"], 3)
        self.assertGreater(out["gpa"]["pc1_abs_cos_with_true_mode"], 0.9)


if __name__ == "__main__":
    unittest.main()
