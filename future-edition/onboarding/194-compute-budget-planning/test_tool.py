import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestBudget(unittest.TestCase):
    def test_formulas(self):
        self.assertEqual(tool.dense_bytes(1000, 500), 2_000_000)
        self.assertEqual(tool.pairwise_bytes(10, 20), 1600)
        self.assertEqual(tool.pairwise_flops(2 * 100, 2 * 100, 5), 4 * tool.pairwise_flops(100, 100, 5))
        self.assertGreater(tool.pca_flops(1000, 200), tool.pca_flops(1000, 100) * 3.9)

    def test_chunk_and_subsample_are_tight(self):
        for budget in (1e6, 3.3e7, 8 * tool.GB):
            for m in (1000, 12345):
                r = tool.max_chunk_rows(m, budget)
                self.assertLessEqual(tool.pairwise_bytes(r, m), budget)
                self.assertGreater(tool.pairwise_bytes(r + 1, m), budget)
            k = tool.max_kernel_subsample(budget)
            self.assertLessEqual(3 * tool.pairwise_bytes(k, k), budget)
            self.assertGreater(3 * tool.pairwise_bytes(k + 1, k + 1), budget)

    def test_chunked_nn_exact(self):
        for s in range(5):
            rng = np.random.default_rng(s)
            A, B = rng.normal(size=(123, 7)), rng.normal(size=(77, 7))
            full = ((A[:, None] - B[None]) ** 2).sum(2).min(1)
            for c in (1, 10, 123, 500):
                np.testing.assert_allclose(tool.chunked_nn_sqdist(A, B, c), full, atol=1e-9)
            self.assertTrue(tool.run(s)["chunked_nn_equals_full"])

    def test_plan_flags_infeasible_knn(self):
        p = tool.plan(150000, 2000, 50, 10000, mem_gb=8)
        knn = [r for r in p["steps"] if r["step"].startswith("all-pairs")][0]
        self.assertFalse(knn["fits"])
        self.assertTrue(p["steps"][0]["fits"])


if __name__ == "__main__":
    unittest.main()
