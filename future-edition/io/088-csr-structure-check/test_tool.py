import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_088_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 6)


class TestCSR(unittest.TestCase):
    def test_roundtrip_and_ops(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            A = T.make_counts(rng, 50, 30, 0.2)
            A[3] = 0  # empty row
            d, i, p = T.csr_from_dense(A)
            self.assertEqual(T.check_csr(d, i, p, A.shape), [])
            self.assertTrue(np.array_equal(T.csr_to_dense(d, i, p, A.shape), A))
            v = rng.normal(size=30)
            self.assertTrue(np.allclose(T.csr_matvec(d, i, p, v), A @ v))
            self.assertTrue(np.allclose(T.csr_row_sums(d, p), A.sum(1)))

    def test_every_corruption_detected(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            A = T.make_counts(rng)
            for name, d, i, p, code in T.corruptions(rng, A):
                codes = [x["code"] for x in T.check_csr(d, i, p, A.shape)]
                self.assertIn(code, codes, (s, name))

    def test_canonicalise_sums_duplicates(self):
        data = np.array([1.0, 2.0, 0.0, 5.0], dtype=np.float32)
        indices = np.array([2, 2, 0, 1], dtype=np.int32)
        indptr = np.array([0, 3, 4], dtype=np.int32)
        d, i, p = T.canonicalise(data, indices, indptr, (2, 3))
        self.assertEqual(d.tolist(), [3.0, 5.0]); self.assertEqual(i.tolist(), [2, 1]); self.assertEqual(p.tolist(), [0, 1, 2])
        self.assertEqual(T.check_csr(d, i, p, (2, 3)), [])

    def test_size_formula(self):
        for s in SEEDS:
            A = T.make_counts(np.random.default_rng(s))
            d, i, p = T.csr_from_dense(A)
            self.assertEqual(d.nbytes + i.nbytes + p.nbytes, len(d) * 8 + (A.shape[0] + 1) * 4)

    def test_index_dtype(self):
        self.assertEqual(T.index_dtype_needed(2 ** 31 - 1, 10), "int32")
        self.assertEqual(T.index_dtype_needed(2 ** 31, 10), "int64")


if __name__ == "__main__":
    unittest.main()
