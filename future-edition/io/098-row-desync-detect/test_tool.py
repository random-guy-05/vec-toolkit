import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_098_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 31)


class TestDesync(unittest.TestCase):
    def test_aligned_vs_scrambled(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            X, C = T.make_tissue(rng, 1500, 20)
            cs = T.cases(rng, X, C)
            r = {k: T.desync_test(*v, n_perm=30, rng=s) for k, v in cs.items()}
            self.assertLess(r["aligned"]["ratio"], 0.9)
            self.assertEqual(r["aligned"]["verdict"], "spatially_coherent")
            for k in ("rows_shuffled", "off_by_one_random_row_order"):
                self.assertAlmostEqual(r[k]["ratio"], 1.0, delta=0.03)
                self.assertEqual(r[k]["verdict"], "no_detectable_alignment")
            # documented blind spot: rows sorted along an axis hide an off-by-one shift
            self.assertEqual(r["off_by_one_rows_sorted_by_x"]["verdict"], "spatially_coherent")

    def test_ratio_is_one_for_unstructured_data(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            X = rng.poisson(3, (1000, 15)).astype(float); C = rng.uniform(size=(1000, 3))
            self.assertAlmostEqual(T.desync_test(X, C, n_perm=10)["ratio"], 1.0, delta=0.03)

    def test_block_located(self):
        for s in SEEDS:
            r = T.run(s)
            self.assertTrue(r["block_found"])
            lo, hi = r["block_found"][0][0], r["block_found"][-1][1]
            self.assertLess(abs(lo - 1200), 80); self.assertLess(abs(hi - 1799), 80)


if __name__ == "__main__":
    unittest.main()
