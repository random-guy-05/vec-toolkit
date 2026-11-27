import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_091_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 10)


class TestDup(unittest.TestCase):
    def test_injected_counts_recovered(self):
        for s in SEEDS:
            X, C, inj = T.make_prediction(np.random.default_rng(s))
            r = T.duplicate_report(X, C)
            self.assertEqual(r["extra_rows_full_duplicate"], inj["full"])
            self.assertEqual(r["extra_rows_expression_only_copy"], inj["expression_only_copy"])
            self.assertEqual(r["extra_rows_coordinate_collision"], inj["coordinate_collision"])
            self.assertEqual(r["near_duplicate_expression_pairs"], inj["near"])
            self.assertEqual(r["distinct_cells"], len(X) - inj["full"])

    def test_clean_has_none(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            X = rng.gamma(1.0, 1.0, (800, 30)); C = rng.normal(size=(800, 3))
            r = T.duplicate_report(X, C)
            self.assertEqual(r["extra_rows_same_expression"], 0)
            self.assertEqual(r["near_duplicate_expression_pairs"], 0)
            self.assertAlmostEqual(r["effective_distinct_expression"], 800.0)

    def test_effective_number_closed_form(self):
        X = np.repeat(np.eye(4), [5, 5, 5, 5], axis=0)    # 4 groups of 5
        self.assertAlmostEqual(T.duplicate_report(X)["effective_distinct_expression"], 4.0)
        X = np.repeat(np.eye(2), [9, 1], axis=0)
        self.assertAlmostEqual(T.duplicate_report(X)["effective_distinct_expression"], 1 / (0.81 + 0.01))

    def test_row_order_invariance(self):
        X, C, _ = T.make_prediction(np.random.default_rng(4), n=1000, k_copy=40, k_jit=20, k_coord=10, k_full=5)
        p = np.random.default_rng(9).permutation(1000)
        a, b = T.duplicate_report(X, C), T.duplicate_report(X[p], C[p], expr_tol=None)
        for k in ("extra_rows_full_duplicate", "extra_rows_expression_only_copy", "extra_rows_coordinate_collision"):
            self.assertEqual(a[k], b[k])


if __name__ == "__main__":
    unittest.main()
