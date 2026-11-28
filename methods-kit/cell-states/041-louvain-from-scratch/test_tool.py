import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

def brute_modularity(A, lab, gamma=1.0):
    n, two_m, k = len(A), A.sum(), A.sum(1)
    q = 0.0
    for i in range(n):
        for j in range(n):
            if lab[i] == lab[j]:
                q += A[i, j] - gamma * k[i] * k[j] / two_m
    return q / two_m


class TestLouvain(unittest.TestCase):
    def test_modularity_matches_double_loop_and_is_permutation_invariant(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            A, _ = tool.planted_graph(rng, [10, 12, 8], 0.5, 0.1)
            lab = rng.integers(0, 4, len(A))
            self.assertAlmostEqual(tool.modularity(A, lab), brute_modularity(A, lab), places=10)
            self.assertAlmostEqual(tool.modularity(A, lab, 1.7), brute_modularity(A, lab, 1.7), places=10)
            p = rng.permutation(len(A))
            self.assertAlmostEqual(tool.modularity(A[np.ix_(p, p)], lab[p]), tool.modularity(A, lab), places=10)

    def test_closed_form_two_cliques(self):
        for size in (4, 6, 9):
            A = tool._two_k(size)
            lab = np.repeat([0, 1], size)
            self.assertAlmostEqual(tool.modularity(A, lab), tool.two_cliques_modularity(size), places=12)
            self.assertAlmostEqual(tool.modularity(A, np.zeros(2 * size, int)), 0.0, places=12)

    def test_recovers_planted_communities(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            A, truth = tool.planted_graph(rng, [40, 50, 30, 45], 0.30, 0.02)
            lab, _ = tool.louvain(A, 1.0, np.random.default_rng(seed))
            self.assertGreater(tool.ari(lab, truth), 0.95)
            self.assertGreaterEqual(tool.modularity(A, lab), tool.modularity(A, truth) - 1e-9)

    def test_local_moving_never_lowers_modularity(self):
        rng = np.random.default_rng(3)
        A, _ = tool.planted_graph(rng, [30, 30, 30], 0.25, 0.05)
        lab = np.arange(len(A))
        q0 = tool.modularity(A, lab)
        tool.local_moving(A, lab, 1.0, rng)
        self.assertGreater(tool.modularity(A, lab), q0)

    def test_resolution_limit_on_ring_of_cliques(self):
        R, cl = tool.ring_of_cliques(30, 5)
        self.assertGreater(tool.modularity(R, cl // 2), tool.modularity(R, cl))
        l1, _ = tool.louvain(R, 1.0, np.random.default_rng(0))
        self.assertLess(l1.max() + 1, 30)                   # cliques merged
        l4, _ = tool.louvain(R, 4.0, np.random.default_rng(0))
        self.assertEqual(tool.ari(l4, cl), 1.0)             # higher gamma resolves them

    def test_more_communities_at_higher_resolution(self):
        for seed in range(3):
            A, _ = tool.planted_graph(np.random.default_rng(seed), [25] * 6, 0.35, 0.05)
            lo = tool.louvain(A, 0.2, np.random.default_rng(0))[0].max()
            hi = tool.louvain(A, 3.0, np.random.default_rng(0))[0].max()
            self.assertLessEqual(lo, hi)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertGreater(out["planted_partition"]["ARI_vs_planted"], 0.9)


if __name__ == "__main__":
    unittest.main()
