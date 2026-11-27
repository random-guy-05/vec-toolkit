import importlib.util
import pathlib
import sys
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_170", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_170"] = tool
_s.loader.exec_module(tool)


class TestWorkerInvariance(unittest.TestCase):
    def test_invariant_design_identical_for_all_worker_counts(self):
        for seed in (0, 7, 21):
            r = tool.demo(seed, n_cells=1000)
            self.assertEqual(r["invariant"]["distinct_outputs"], 1)
            self.assertEqual(r["invariant"]["reduction_distinct_values"], 1)
            self.assertEqual(r["naive"]["distinct_outputs"], len(r["worker_counts"]))

    def test_chunk_stream_depends_only_on_seed_and_index(self):
        a = tool.chunk_streams(5, 4)[2].random(3)
        b = tool.chunk_streams(5, 10)[2].random(3)
        c = tool.chunk_streams(6, 4)[2].random(3)
        self.assertTrue(np.array_equal(a, b))
        self.assertFalse(np.array_equal(a, c))

    def test_shape_and_n_cells_not_multiple_of_chunk(self):
        mu = np.ones(tool.N_GENES)
        for n in (1, 127, 129, 1000):
            self.assertEqual(tool.invariant_parallel(3, n, 3, mu).shape, (n, tool.N_GENES))


if __name__ == "__main__":
    unittest.main()
