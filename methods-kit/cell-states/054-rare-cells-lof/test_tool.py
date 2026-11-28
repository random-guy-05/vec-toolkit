import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

def lof_brute(X, k):
    n = len(X)
    D = np.array([[np.linalg.norm(a - b) for b in X] for a in X])
    nn, kd = [], []
    for p in range(n):
        order = [j for j in np.argsort(D[p], kind="stable") if j != p][:k]
        nn.append(order)
        kd.append(D[p, order[-1]])
    lrd = np.array([1.0 / np.mean([max(kd[o], D[p, o]) for o in nn[p]]) for p in range(n)])
    return np.array([np.mean([lrd[o] for o in nn[p]]) / lrd[p] for p in range(n)])


class TestLOF(unittest.TestCase):
    def test_matches_definition(self):
        for seed in range(4):
            X = np.random.default_rng(seed).normal(size=(50, 3))
            for k in (3, 7):
                np.testing.assert_allclose(tool.lof(X, k), lof_brute(X, k), rtol=1e-9)

    def test_regular_line_interior_is_exactly_one(self):
        X = np.arange(30.0)[:, None]
        s = tool.lof(X, 2)
        np.testing.assert_allclose(s[3:-3], 1.0, atol=1e-12)
        self.assertGreater(s[0], 1.0)

    def test_scale_and_shift_invariance(self):
        X = np.random.default_rng(1).normal(size=(80, 4))
        np.testing.assert_allclose(tool.lof(X, 6), tool.lof(5.0 * X + 3.0, 6), rtol=1e-9)

    def test_homogeneous_cloud_is_about_one_and_isolated_point_is_large(self):
        rng = np.random.default_rng(2)
        X = rng.normal(size=(400, 5))
        s = tool.lof(X, 15)
        self.assertAlmostEqual(np.median(s), 1.0, delta=0.12)
        Y = np.vstack([X, np.full((1, 5), 12.0)])
        self.assertGreater(tool.lof(Y, 15)[-1], 5.0)

    def test_rare_group_is_visible_only_when_k_reaches_its_size(self):
        for seed in range(4):
            X, kind = tool.make_cells(np.random.default_rng(seed), n_rare=10)
            keep = kind <= 1
            rare = kind == 1
            small = tool.auroc(tool.lof(X, 5)[keep], rare[keep])
            large = tool.auroc(tool.lof(X, 20)[keep], rare[keep])
            self.assertLess(small, 0.7)
            self.assertGreater(large, 0.95)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertEqual(out["rare_group_size"], 10)


if __name__ == "__main__":
    unittest.main()
