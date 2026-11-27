import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

SEEDS = [0, 1, 2, 3, 7]


class TestDE(unittest.TestCase):
    def test_low_expression_is_noisier(self):
        for s in SEEDS:
            r = tool.run(s)["by_expression_tier(pseudocount_1_cpm)"]
            self.assertGreater(r["low"]["null_gene_log2fc_sd"], 2 * r["high"]["null_gene_log2fc_sd"])
            self.assertGreater(r["high"]["de_gene_corr_with_truth"], 0.9)

    def test_pseudocount_shrinks_monotonically(self):
        rng = np.random.default_rng(0)
        a, b = rng.uniform(0, 50, 200), rng.uniform(0, 50, 200)
        prev = None
        for c in (0.01, 0.1, 1, 10, 100):
            v = np.abs(np.log2((b + c) / (a + c)))
            if prev is not None:
                self.assertTrue(np.all(v <= prev + 1e-12))
            prev = v
        for s in SEEDS:
            p = tool.run(s)["pseudocount_effect"]
            lows = [p[k]["median_abs_log2fc_DE_low_tier"] for k in ("0.1", "1.0", "10.0", "100.0")]
            self.assertTrue(all(x >= y for x, y in zip(lows, lows[1:])))

    def test_filtering_improves_top_list(self):
        for s in SEEDS:
            r = tool.run(s)
            self.assertGreater(r["top20_precision"]["filtered_expr_and_agreement"],
                               r["top20_precision"]["raw_abs_log2fc"])
            self.assertGreaterEqual(r["top20_raw_from_low_tier"], 10)

    def test_table_identities(self):
        A = np.array([[10, 90], [20, 180]])
        t = tool.de_table(A, A, 1.0)
        np.testing.assert_allclose(t["log2fc"], 0.0)
        B = np.array([[20, 80], [40, 160]])
        t = tool.de_table(A, B, 0.0)
        self.assertAlmostEqual(t["log2fc"][0], 1.0)


if __name__ == "__main__":
    unittest.main()
