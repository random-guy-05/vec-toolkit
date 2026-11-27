import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

SEEDS = [0, 1, 2, 3, 7]


class TestGRN(unittest.TestCase):
    def test_solve_equals_iteration(self):
        for s in SEEDS:
            W, b = tool.build_network(np.random.default_rng(s))
            self.assertLess(max(abs(np.linalg.eigvals(W))), 1.0)
            np.testing.assert_allclose(tool.steady_state(W, b), tool.iterate_steady_state(W, b), atol=1e-8)

    def test_only_descendants_move(self):
        for s in SEEDS:
            W, b = tool.build_network(np.random.default_rng(s))
            for k in (tool.REG_A, tool.REG_B, tool.SHARED[0], tool.BACKGROUND[0]):
                d = tool.knockout(W, b, k)
                desc = tool.descendants(W, k)
                outside = [i for i in range(tool.N) if i not in desc]
                self.assertLess(np.max(np.abs(d[outside])), 1e-10)
                x = tool.steady_state(W, b)
                self.assertAlmostEqual(d[k], -x[k], places=9)

    def test_no_overlap_means_orthogonal(self):
        for s in SEEDS:
            W, b = tool.build_network(np.random.default_rng(s), shared_strength=0.0)
            self.assertAlmostEqual(tool.compare(W, b)["cosine_A_vs_B"], 0.0, places=12)

    def test_overlap_increases_similarity(self):
        for s in SEEDS:
            sw = tool.run(s)["shared_strength_sweep"]
            cos = [sw[k]["cosine_A_vs_B"] for k in ("0.0", "0.5", "1.0", "2.0")]
            self.assertTrue(all(b > a for a, b in zip(cos, cos[1:])), cos)


if __name__ == "__main__":
    unittest.main()
