import importlib.util
import math
import pathlib
import sys
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_169", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_169"] = tool
_s.loader.exec_module(tool)


class TestSummationOrder(unittest.TestCase):
    def test_float32_sums_respect_error_bound(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            x = (rng.standard_normal(50_000) * rng.lognormal(0, 1, 50_000)).astype(np.float32)
            s = tool.exact_sum(x)
            bound = tool.gamma(x.size - 1) * float(np.abs(x.astype(np.float64)).sum())
            for v in tool.order_variants(x, rng).values():
                self.assertLessEqual(abs(float(v) - s), bound)

    def test_fsum_is_order_independent_and_exact_on_known_case(self):
        rng = np.random.default_rng(3)
        x = rng.standard_normal(10_000).astype(np.float32)
        ref = tool.exact_sum(x)
        for _ in range(5):
            self.assertEqual(tool.exact_sum(x[rng.permutation(x.size)]), ref)
        self.assertEqual(tool.exact_sum([1e16, 1.0, -1e16]), 1.0)  # naive left-to-right gives 0.0
        self.assertEqual((1e16 + 1.0) - 1e16, 0.0)

    def test_order_changes_float32_result_somewhere(self):
        rng = np.random.default_rng(0)
        x = rng.lognormal(0, 2, 100_000).astype(np.float32)
        self.assertGreater(len(set(float(v) for v in tool.order_variants(x, rng).values())), 1)

    def test_top_k_tiebreak_and_demo(self):
        self.assertEqual(tool.top_k(np.array([1.0, 2.0, 2.0]), ["c", "b", "a"], 2), ["a", "b"])
        naive_counts = []
        for seed in (1, 2, 7):
            r = tool.demo(seed)
            self.assertEqual(r["top_k_selection"]["distinct_sets_exact_sum_with_name_tiebreak"], 1)
            self.assertEqual(r["fsum_distinct_over_shuffles"], 1)
            self.assertTrue(r["all_within_bound"])
            naive_counts.append(r["top_k_selection"]["distinct_sets_float32_argsort"])
        self.assertGreater(max(naive_counts), 1)


if __name__ == "__main__":
    unittest.main()
