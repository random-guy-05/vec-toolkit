import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_094_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 19)


class TestChunked(unittest.TestCase):
    def test_any_chunking_matches_full(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            X = T.make_matrix(rng, 997, 40)
            F = X.astype(np.float64)
            for ch in (1, 7, 100, 997, 5000):
                st, tot = T.chunked_stats(X, ch)
                self.assertTrue(np.allclose(st.mean, F.mean(0), rtol=1e-12, atol=0))
                self.assertTrue(np.allclose(st.var(), F.var(0), rtol=1e-9))
                self.assertTrue(np.allclose(st.var(1), F.var(0, ddof=1), rtol=1e-9))
                self.assertTrue(np.array_equal(st.min, F.min(0)) and np.array_equal(st.max, F.max(0)))
                self.assertTrue(np.allclose(tot, F.sum(1)))

    def test_merge_commutes(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            A, B = rng.normal(3, 2, (50, 5)), rng.normal(-1, 0.5, (80, 5))
            ab = T.RunningStats(5).update(A).merge(T.RunningStats(5).update(B))
            ba = T.RunningStats(5).update(B).merge(T.RunningStats(5).update(A))
            self.assertTrue(np.allclose(ab.mean, ba.mean) and np.allclose(ab.m2, ba.m2))
            self.assertTrue(np.allclose(ab.var(), np.vstack([A, B]).var(0)))

    def test_naive_float32_fails_on_offset(self):
        for s in (0, 7):
            r = T.run(s, n=6000, g=40, chunk_rows=700)
            self.assertGreater(r["offset_genes_naive_rel_err"], 0.5)
            self.assertLess(r["offset_genes_chunked_rel_err"], 1e-6)
            self.assertLess(r["max_rel_err_var"], 1e-9)
            self.assertTrue(r["nnz_exact"])


if __name__ == "__main__":
    unittest.main()
