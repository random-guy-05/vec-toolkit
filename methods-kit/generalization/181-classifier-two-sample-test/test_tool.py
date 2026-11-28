import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestC2ST(unittest.TestCase):
    def test_null_is_calibrated(self):
        p = []
        for s in range(60):
            rng = np.random.default_rng(1000 + s)
            A, B = tool.simulate(rng, 150, 15)
            p.append(tool.c2st(A, B, seed=s)["p_normal"])
        p = np.array(p)
        self.assertLess(np.mean(p < 0.05), 0.13)
        self.assertGreater(np.mean(p), 0.35)

    def test_planted_shift_detected(self):
        for s in range(8):
            rng = np.random.default_rng(s)
            A, B = tool.simulate(rng, 200, 20, mean_shift=0.8)
            self.assertLess(tool.c2st(A, B, seed=s)["p_normal"], 0.01)

    def test_accuracy_rises_with_shift(self):
        acc = []
        for m in (0.0, 0.4, 0.8, 1.6):
            acc.append(np.mean([tool.c2st(*tool.simulate(np.random.default_rng(s), 200, 20, mean_shift=m), seed=s)["accuracy"] for s in range(6)]))
        self.assertTrue(np.all(np.diff(acc) > 0))

    def test_variance_shift_needs_quadratic_features(self):
        lin, quad = [], []
        for s in range(6):
            A, B = tool.simulate(np.random.default_rng(s), 300, 10, scale=2.5)
            lin.append(tool.c2st(A, B, seed=s)["accuracy"])
            quad.append(tool.c2st(A, B, quad=True, seed=s)["accuracy"])
        self.assertLess(np.mean(lin), 0.56)
        self.assertGreater(np.mean(quad), 0.6)

    def test_permutation_p_agrees(self):
        A, B = tool.simulate(np.random.default_rng(3), 100, 10, mean_shift=0.7)
        r = tool.c2st(A, B, n_perm=30, seed=3)
        self.assertLessEqual(r["p_perm"], 2 / 31)
        A, B = tool.simulate(np.random.default_rng(4), 100, 10)
        self.assertGreater(tool.c2st(A, B, n_perm=30, seed=4)["p_perm"], 0.03)

    def test_weights_point_at_shifted_genes(self):
        for s in range(5):
            A, B = tool.simulate(np.random.default_rng(s), 300, 20, mean_shift=0.8, n_shifted=3)
            w = tool.shift_directions(A, B)
            self.assertEqual(set(np.argsort(-np.abs(w))[:3]), {0, 1, 2})

    def test_logreg_separable_direction(self):
        rng = np.random.default_rng(0)
        X = rng.normal(size=(400, 3))
        y = (X[:, 1] > 0).astype(float)
        b, w = tool.fit_logreg(X, y, 0.1)
        self.assertEqual(int(np.argmax(np.abs(w))), 1)


if __name__ == "__main__":
    unittest.main()
