import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestConsensus(unittest.TestCase):
    def test_matrix_properties(self):
        X, _ = tool.make_blobs(np.random.default_rng(0), 3, 30, 5, 2.0)
        M = tool.consensus_matrix(X, 3, np.random.default_rng(1), n_rep=30)
        self.assertTrue(np.allclose(M, M.T))
        self.assertTrue(np.all((M >= 0) & (M <= 1)))
        self.assertTrue(np.all(np.diag(M) == 1))

    def test_well_separated_clusters_give_binary_consensus(self):
        for seed in range(3):
            X, truth = tool.make_blobs(np.random.default_rng(seed), 3, 40, 6, 7.0)
            M = tool.consensus_matrix(X, 3, np.random.default_rng(seed), n_rep=30)
            same = truth[:, None] == truth[None, :]
            self.assertGreater(M[same].min(), 0.99)
            self.assertLess(M[~same].max(), 0.01)
            self.assertEqual(tool.pac(M), 0.0)

    def test_over_splitting_raises_pac(self):
        for seed in range(3):
            X, _ = tool.make_blobs(np.random.default_rng(seed), 3, 40, 6, 7.0)
            p3 = tool.pac(tool.consensus_matrix(X, 3, np.random.default_rng(seed), n_rep=40))
            p7 = tool.pac(tool.consensus_matrix(X, 7, np.random.default_rng(seed), n_rep=40))
            self.assertGreater(p7, p3 + 0.05)

    def test_average_linkage_separates_two_groups_and_edge_cases(self):
        rng = np.random.default_rng(2)
        X = np.vstack([rng.normal(0, 1, (12, 3)), rng.normal(8, 1, (9, 3))])
        D = np.sqrt(tool.sqdist(X, X))
        lab = tool.average_linkage_labels(D, 2)
        self.assertEqual(tool.ari(lab, np.repeat([0, 1], [12, 9])), 1.0)
        # k = n gives singletons, k = 1 gives one cluster
        self.assertEqual(len(np.unique(tool.average_linkage_labels(D, 21))), 21)
        self.assertEqual(len(np.unique(tool.average_linkage_labels(D, 1))), 1)

    def test_choose_k_rule(self):
        self.assertEqual(tool.choose_k({2: 0.0, 3: 0.02, 4: 0.03, 5: 0.3}), 4)
        self.assertEqual(tool.choose_k({2: 0.4, 3: 0.2}), 3)

    def test_demo_runs(self):
        out = tool.run_demo(3)
        self.assertGreater(out["ARI_consensus_labels"], 0.9)


if __name__ == "__main__":
    unittest.main()
