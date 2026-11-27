import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_086_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 8)


class TestHashSubsample(unittest.TestCase):
    def test_order_invariance_and_nesting(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            ids = [f"c{x}" for x in rng.choice(10 ** 6, 800, replace=False)]
            perm = rng.permutation(800)
            ids_p = [ids[i] for i in perm]
            a = {ids[i] for i in T.hash_top_k(ids, 150, "s")}
            b = {ids_p[i] for i in T.hash_top_k(ids_p, 150, "s")}
            self.assertEqual(a, b)
            for k in (10, 50, 149):
                self.assertTrue({ids[i] for i in T.hash_top_k(ids, k, "s")} <= a)
            self.assertEqual(len(T.hash_top_k(ids, 150, "s")), 150)

    def test_fraction_mask_is_threshold_monotone(self):
        ids = [f"c{i}" for i in range(2000)]
        m1, m2 = T.hash_keep_fraction(ids, 0.1), T.hash_keep_fraction(ids, 0.3)
        self.assertTrue(np.all(m2[m1]))
        self.assertLess(abs(m2.mean() - 0.3), 4 * np.sqrt(0.3 * 0.7 / 2000))

    def test_uniformity(self):
        u = T.hash_uniform([f"x{i}" for i in range(4000)], "salt")
        hist = np.bincount((u * 10).astype(int), minlength=10)
        chi2 = ((hist - 400) ** 2 / 400).sum()
        self.assertLess(chi2, 30)  # df=9, p << 0.001 threshold

    def test_cli_properties(self):
        for s in SEEDS:
            r = T.run(s, n=2000, k=400)
            self.assertEqual(r["reorder_overlap_hash"], 1.0)
            self.assertLess(r["reorder_overlap_rng_positions"], 0.5)
            self.assertTrue(r["nested_half_cap_subset"])
            self.assertGreater(r["add_10pct_cells_old_kept"], 0.85)
            self.assertLess(r["different_salt_overlap"], 0.35)


if __name__ == "__main__":
    unittest.main()
