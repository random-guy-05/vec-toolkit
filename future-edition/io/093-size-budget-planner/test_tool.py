import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_093_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 15)


class TestBudget(unittest.TestCase):
    def test_formula_matches_real_arrays(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            n, g = int(rng.integers(20, 80)), int(rng.integers(10, 60))
            A = T.sample_matrix(rng, n, g, 0.2, "counts")
            r, c = np.nonzero(A)
            data, idx = A[r, c], c.astype(np.int32)
            ptr = np.zeros(n + 1, dtype=np.int64)
            self.assertEqual(data.nbytes + idx.nbytes + ptr.nbytes, T.bytes_csr(n, len(data), 4, 4, 8))
            self.assertEqual(A.nbytes, T.bytes_dense(n, g, 4))

    def test_breakeven_closed_form(self):
        for n, g in ((100, 500), (1000, 32000), (7, 3)):
            d = T.breakeven_density(n, g, 4, 4, 8)
            nnz = d * n * g
            self.assertAlmostEqual(nnz * 8 + (n + 1) * 8, n * g * 4, delta=1e-6 * n * g)
            self.assertLess(d, 0.5)

    def test_max_cells_is_tight(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            g, dens, budget = int(rng.integers(100, 5000)), float(rng.uniform(0.01, 0.6)), int(rng.integers(10 ** 6, 10 ** 9))
            for storage in ("dense", "csr"):
                m = T.max_cells(budget, g, dens, storage, 4)
                f = lambda n: T.x_bytes(n, g, dens, storage, 4) + T.other_bytes(n, g)
                self.assertLessEqual(f(m), budget)
                self.assertGreater(f(m + 1), budget)

    def test_compression_orders(self):
        rng = np.random.default_rng(3)
        C = T.sample_matrix(rng, 100, 400, 0.1, "counts")
        noise = rng.random((100, 400)).astype(np.float32)
        self.assertLess(T.zlib_ratio(C), T.zlib_ratio(noise))
        self.assertGreater(T.zlib_ratio(noise), 0.8)


if __name__ == "__main__":
    unittest.main()
