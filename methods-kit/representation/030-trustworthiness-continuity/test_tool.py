import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestTrustworthinessContinuity(unittest.TestCase):
    def test_rank_matrix_is_a_permutation_per_row(self):
        X = np.random.default_rng(0).standard_normal((40, 3))
        R = tool.rank_matrix(X)
        self.assertTrue(np.all(np.diag(R) == 0))
        for row in R:
            self.assertEqual(sorted(row.tolist()), list(range(40)))

    def test_agrees_with_brute_force_and_coranking(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X = rng.standard_normal((35, 6))
            Y = X[:, :2] + 0.5 * rng.standard_normal((35, 2))
            RX, RY = tool.rank_matrix(X), tool.rank_matrix(Y)
            Q = tool.coranking_matrix(RX, RY)
            self.assertEqual(int(Q.sum()), 35 * 34)
            for k in (1, 4, 10):
                t, c = tool.trustworthiness(X, Y, k, RX, RY), tool.continuity(X, Y, k, RX, RY)
                tb, cb = tool.brute_force_tc(X, Y, k)
                tq, cq = tool.tc_from_coranking(Q, k)
                self.assertAlmostEqual(t, tb, places=12)
                self.assertAlmostEqual(c, cb, places=12)
                self.assertAlmostEqual(t, tq, places=12)
                self.assertAlmostEqual(c, cq, places=12)

    def test_identity_and_similarity_invariance(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = rng.standard_normal((50, 3))
            Qm, _ = np.linalg.qr(rng.standard_normal((3, 3)))
            Y = 3.7 * X @ Qm + rng.standard_normal(3)          # rotation, scale, shift keep all ranks
            for k in (3, 10):
                self.assertAlmostEqual(tool.trustworthiness(X, Y, k), 1.0, places=12)
                self.assertAlmostEqual(tool.continuity(X, Y, k), 1.0, places=12)

    def test_swapping_roles_swaps_measures(self):
        rng = np.random.default_rng(3)
        X = rng.standard_normal((45, 5))
        Y = rng.standard_normal((45, 2)) + X[:, :2]
        self.assertAlmostEqual(tool.trustworthiness(X, Y, 6), tool.continuity(Y, X, 6), places=12)

    def test_random_map_matches_closed_form(self):
        n, k = 120, 8
        vals = []
        for seed in range(25):
            rng = np.random.default_rng(seed)
            X, Y = rng.standard_normal((n, 4)), rng.standard_normal((n, 2))
            vals.append(tool.trustworthiness(X, Y, k))
        self.assertAlmostEqual(np.mean(vals), tool.expected_random(n, k), delta=0.01)

    def test_bounded_on_badly_scrambled_maps(self):
        # the normaliser is the largest possible penalty, so T and C stay in [0, 1] even for a map that splits
        # neighbouring cells of a line into two far groups
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X = np.sort(rng.uniform(0, 1, 60))[:, None]
            Y = (np.arange(60) % 2 * 100 + rng.uniform(0, 1, 60))[:, None]   # alternate cells split into two far groups
            for k in (2, 10, 29):
                t, c = tool.trustworthiness(X, Y, k), tool.continuity(X, Y, k)
                self.assertTrue(0.0 <= t <= 1.0 and 0.0 <= c <= 1.0)

    def test_fold_hurts_trust_tear_hurts_continuity(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, theta = tool.make_ring(rng, n=200)
            maps = tool.embeddings_of_ring(X, theta, n_pieces=10, rng=np.random.default_rng(seed + 10))
            k = 8
            f, t = maps["fold_projection_to_1d"], maps["tear_into_10_arcs"]
            self.assertLess(tool.trustworthiness(X, f, k), tool.continuity(X, f, k) - 0.1)
            self.assertLess(tool.continuity(X, t, k), tool.trustworthiness(X, t, k) - 0.03)
            p = maps["faithful_pca"]
            self.assertGreater(min(tool.trustworthiness(X, p, k), tool.continuity(X, p, k)), 0.98)

    def test_invalid_k(self):
        X = np.zeros((10, 2)) + np.arange(10)[:, None]
        with self.assertRaises(ValueError):
            tool.trustworthiness(X, X, 5)


if __name__ == "__main__":
    unittest.main()
