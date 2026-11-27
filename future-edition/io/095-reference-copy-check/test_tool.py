import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_095_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 17)


class TestCopy(unittest.TestCase):
    def test_injected_fractions_recovered(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            A, B = T.make_sources(rng, 1200, 1200, 30)
            P, truth = T.build_prediction(rng, A, B, n=1000)
            r = T.copy_check(P, B)
            self.assertEqual(set(r["flags"]["exact"].tolist()), set(np.flatnonzero(truth == 1).tolist()))
            near = set(r["flags"]["near"].tolist()); true_near = set(np.flatnonzero(truth == 2).tolist())
            self.assertTrue(true_near <= near)
            self.assertLessEqual(len(near - true_near), 0.01 * len(P) + 3 * r["baseline_near_frac"] * len(P))

    def test_clean_prediction_has_no_flags(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            A, B = T.make_sources(rng, 1000, 1000, 30)
            r = T.copy_check(A[:600], B)           # independent draw from the same biology
            self.assertEqual(r["exact_copy_frac"], 0.0)
            self.assertLess(r["near_copy_frac"], 0.01)
            self.assertLess(abs(r["near_copy_excess"]), 0.01)

    def test_fingerprint_dtype_stable(self):
        X = np.random.default_rng(1).normal(size=(100, 20))
        self.assertEqual(T.row_fingerprints(X), T.row_fingerprints(X.astype(np.float32)))
        self.assertEqual(T.row_fingerprints(np.array([[-0.0001]])), T.row_fingerprints(np.array([[0.0]])))

    def test_permutation_invariance(self):
        rng = np.random.default_rng(4)
        A, B = T.make_sources(rng, 800, 800, 20)
        P, truth = T.build_prediction(rng, A, B, n=500)
        p = rng.permutation(500)
        a, b = T.copy_check(P, B), T.copy_check(P[p], B)
        self.assertEqual(a["exact_copy_frac"], b["exact_copy_frac"])
        self.assertEqual(a["near_copy_frac"], b["near_copy_frac"])


if __name__ == "__main__":
    unittest.main()
