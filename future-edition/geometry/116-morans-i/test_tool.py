import importlib.util
import itertools
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _rook_grid(m):
    idx = np.arange(m * m).reshape(m, m)
    i = np.concatenate([idx[:, :-1].ravel(), idx[:-1, :].ravel()])
    j = np.concatenate([idx[:, 1:].ravel(), idx[1:, :].ravel()])
    return idx, i, j


class TestMoransI(unittest.TestCase):
    def test_checkerboard_is_minus_one(self):
        for m in (4, 6, 10):
            idx, i, j = _rook_grid(m)
            r, c = np.divmod(np.arange(m * m), m)
            x = np.where((r + c) % 2 == 0, 1.0, -1.0)
            self.assertAlmostEqual(tool.morans_i(x, i, j), -1.0, places=12)

    def test_complete_graph_gives_null_mean_exactly(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            n = 30
            i, j = np.triu_indices(n, 1)
            x = rng.gamma(2.0, size=n)
            self.assertAlmostEqual(tool.morans_i(x, i, j), -1.0 / (n - 1), places=12)

    def test_null_moments_exact_by_enumeration(self):
        # all 7! permutations of a small weighted graph
        rng = np.random.default_rng(0)
        n = 7
        i, j = np.triu_indices(n, 1)
        keep = rng.random(len(i)) < 0.5
        i, j = i[keep], j[keep]
        w = rng.uniform(0.2, 2.0, len(i))
        x = rng.exponential(size=n)
        vals = np.array([tool.morans_i(x[list(p)], i, j, w) for p in itertools.permutations(range(n))])
        E, V = tool.null_moments(x, i, j, w)
        self.assertAlmostEqual(vals.mean(), E, places=10)
        self.assertAlmostEqual(vals.var(), V, places=10)

    def test_permutation_sd_matches_analytic(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 1500)
            i, j = tool.radius_edges(X, 40.0)
            x = np.log1p(rng.poisson(2.0, 1500).astype(float))
            _, _, null = tool.permutation_test(x, i, j, n_perm=1000, seed=seed)
            E, V = tool.null_moments(x, i, j)
            self.assertAlmostEqual(null.std() / np.sqrt(V), 1.0, delta=0.1)
            self.assertLess(abs(null.mean() - E), 4 * np.sqrt(V / 1000))

    def test_affine_invariance_and_vectorised(self):
        rng = np.random.default_rng(1)
        X = tool.ellipsoid_cloud(rng, 800)
        i, j = tool.radius_edges(X, 40.0)
        x = tool.smooth_field(X, 60.0, rng)
        a = tool.morans_i(x, i, j)
        self.assertAlmostEqual(tool.morans_i(-3.0 * x + 7.0, i, j), a, places=12)
        M = np.column_stack([x, 2 * x + 1, rng.normal(size=800)])
        v = tool.morans_i(M, i, j)
        self.assertAlmostEqual(v[0], a, places=12)
        self.assertAlmostEqual(v[1], a, places=12)

    def test_smooth_positive_shuffled_null_smoothing_inflates(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 2000)
            i, j = tool.radius_edges(X, 35.0)
            T = tool.make_expression(X, [tool.smooth_field(X, 60.0, rng), rng.normal(size=2000)], rng)
            I = tool.morans_i(T, i, j)
            E, V = tool.null_moments(T[:, 1], i, j)
            self.assertGreater(I[0], 0.3)
            self.assertLess(abs(I[1] - E), 4 * np.sqrt(V))
            Is = tool.morans_i(T[rng.permutation(2000)], i, j)
            self.assertTrue(np.all(np.abs(Is) < 0.05))
            Ism = tool.morans_i(tool.neighbour_mean(T, i, j, 2000), i, j)
            self.assertTrue(np.all(Ism > I + 0.1))

    def test_correlogram_decays_with_distance(self):
        rng = np.random.default_rng(4)
        X = tool.ellipsoid_cloud(rng, 2500)
        x = tool.smooth_field(X, 40.0, rng)
        vals = [tool.morans_i(x, *tool.radius_edges(X, hi, lo)) for lo, hi in ((0, 20), (20, 50), (50, 120))]
        self.assertTrue(vals[0] > vals[1] > vals[2])

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertLess(out["prediction_diagnostic"]["replicate"]["mean_abs_diff_vs_truth"], 0.05)


if __name__ == "__main__":
    unittest.main()
