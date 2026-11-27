import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _reflection(rng):
    n = rng.normal(size=3)
    n /= np.linalg.norm(n)
    return np.eye(3) - 2 * np.outer(n, n)


class TestChirality(unittest.TestCase):
    def test_invariant_under_proper_similarity_and_reordering(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X, lab = tool.asymmetric_organ(rng, 2000, tool.STRONG)
            W = tool.one_hot(lab, (1, 2, 3))
            c = tool.chirality_index(X, W)
            R = tool.random_rotation(rng)
            Y = rng.uniform(0.2, 5.0) * X @ R.T + rng.normal(0, 500, 3)
            p = rng.permutation(len(X))
            self.assertAlmostEqual(tool.chirality_index(Y[p], W[p]), c, places=10)

    def test_any_reflection_flips_sign(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X, lab = tool.asymmetric_organ(rng, 2000, tool.STRONG)
            W = tool.one_hot(lab, (1, 2, 3))
            c = tool.chirality_index(X, W)
            M = _reflection(rng) @ tool.random_rotation(rng)      # improper, det -1
            self.assertAlmostEqual(np.linalg.det(M), -1.0, places=10)
            self.assertAlmostEqual(tool.chirality_index(X @ M.T, W), -c, places=10)

    def test_field_swap_flips_sign_and_bounds(self):
        rng = np.random.default_rng(1)
        X, lab = tool.asymmetric_organ(rng, 2000, tool.STRONG)
        W = tool.one_hot(lab, (1, 2, 3))
        c = tool.chirality_index(X, W)
        self.assertAlmostEqual(tool.chirality_index(X, W[:, [1, 0, 2]]), -c, places=12)
        self.assertLessEqual(abs(c), 1.0)

    def test_closed_form_orthogonal_centroids(self):
        # octahedron vertices, overall centroid 0; fields on +x, +y, +z -> chi = det(I) = +1
        X2 = np.array([[1.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0], [-1.0, 0, 0], [0, -1.0, 0], [0, 0, -1.0]])
        W2 = np.zeros((6, 3))
        W2[0, 0] = W2[1, 1] = W2[2, 2] = 1.0
        self.assertAlmostEqual(tool.chirality_index(X2, W2), 1.0, places=12)
        self.assertAlmostEqual(tool.chirality_index(X2 * np.array([1, 1, -1.0]), W2), -1.0, places=12)

    def test_planar_configuration_is_undecided(self):
        rng = np.random.default_rng(2)
        planar = [(170.0, 0.0, 0.0), (-60.0, 140.0, 0.0), (-60.0, -140.0, 0.0)]
        X, lab = tool.asymmetric_organ(rng, 3000, planar)
        X[:, 2] *= np.where(rng.random(3000) < 0.5, 1, -1)        # z-symmetric: no handedness
        W = tool.one_hot(lab, (1, 2, 3))
        b = tool.bootstrap_chirality(X, W, n_boot=200)
        self.assertLess(abs(b[0]), 0.05)
        self.assertEqual(tool.handedness_call(b, b), "undecided")

    def test_calls_correct_for_strong_asymmetry(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X, lab = tool.asymmetric_organ(rng, 3000, tool.STRONG)
            ref = tool.bootstrap_chirality(X, tool.one_hot(lab, (1, 2, 3)), n_boot=150)
            Xp, lp = tool.asymmetric_organ(rng, 3000, tool.STRONG)
            Wp = tool.one_hot(lp, (1, 2, 3))
            Xp = Xp @ tool.random_rotation(rng).T
            self.assertEqual(tool.handedness_call(ref, tool.bootstrap_chirality(Xp, Wp, n_boot=150)), "same")
            self.assertEqual(tool.handedness_call(ref, tool.bootstrap_chirality(Xp @ tool.MIRROR.T, Wp, n_boot=150)), "mirrored")

    def test_distance_only_metrics_are_mirror_blind(self):
        rng = np.random.default_rng(3)
        X, lab = tool.asymmetric_organ(rng, 1500, tool.STRONG)
        Xm = X @ _reflection(rng).T
        self.assertAlmostEqual(tool.d2_w1(X, Xm), 0.0, places=8)
        K, Km = (tool.neighbourhood_composition(Z, lab, 4, 30.0) for Z in (X, Xm))
        self.assertTrue(np.allclose(K, Km, atol=1e-12))

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertEqual(out["strong_asymmetry"]["prediction_mirrored"]["call"], "mirrored")
        self.assertEqual(sum(v["wrong"] for v in out["weak_asymmetry_calls_out_of_12"].values()), 0)


if __name__ == "__main__":
    unittest.main()
