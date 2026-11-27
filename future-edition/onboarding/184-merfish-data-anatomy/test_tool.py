import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestMerfish(unittest.TestCase):
    def test_sections_and_spacing_recovered(self):
        for s in range(4):
            rng = np.random.default_rng(s)
            for ns, dz in ((8, 10.0), (12, 15.0)):
                X, xyz, info = tool.generate_merfish_like(rng, n_cells=2000, n_genes=100,
                                                          n_sections=ns, dz=dz)
                c, sizes = tool.find_sections(xyz[:, 2])
                self.assertEqual(c.size, ns)
                self.assertLess(abs(np.median(np.diff(c)) - dz), 0.1 * dz)
                self.assertEqual(sizes.sum(), 2000)

    def test_patterned_genes_rank_top(self):
        for s in range(4):
            r = tool.run(s)
            self.assertGreaterEqual(r["top5_patterned_that_are_true_gradients"], 5)

    def test_counts_low_and_sparse(self):
        rng = np.random.default_rng(1)
        X, xyz, _ = tool.generate_merfish_like(rng, n_cells=1000, n_genes=500, median_counts=150)
        d = tool.describe_spatial(X, xyz)
        self.assertLess(abs(d["counts_per_cell_quantiles_5_50_95"][1] - 150) / 150, 0.15)
        self.assertGreater(d["fraction_zero_entries"], 0.6)
        self.assertTrue(np.all(np.sum((xyz / np.array([400, 250, 200.0])) ** 2, 1) <= 1.05))

    def test_deterministic(self):
        self.assertEqual(tool.run(3), tool.run(3))


if __name__ == "__main__":
    unittest.main()
