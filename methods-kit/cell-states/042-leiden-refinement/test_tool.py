import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

def planted(seed):
    rng = np.random.default_rng(seed)
    lab = np.repeat(np.arange(4), 35)
    P = np.where(lab[:, None] == lab[None, :], 0.3, 0.02)
    U = np.triu(rng.random(P.shape) < P, 1)
    return (U | U.T).astype(float), lab


class TestLeiden(unittest.TestCase):
    def test_components_counter(self):
        A = np.zeros((6, 6))
        A[0, 1] = A[1, 0] = A[2, 3] = A[3, 2] = A[3, 4] = A[4, 3] = 1
        self.assertEqual(tool.n_components(A, np.arange(6)), 3)
        self.assertEqual(tool.n_components(A, np.array([0, 1])), 1)
        self.assertEqual(tool.n_components(A, np.array([0, 2])), 2)

    def test_local_moving_can_disconnect_a_community(self):
        A, lab0 = tool.bridge_graph()
        for seed in range(5):
            lab = lab0.copy()
            tool.local_moving(A, lab, 1.0, np.random.default_rng(seed))
            self.assertEqual(lab[10], 1)                               # bridge left for D
            bad = tool.disconnected_communities(A, lab)
            self.assertEqual(bad, [(0, 2)])                            # X and Y share label 0

    def test_refinement_is_connected_and_nested(self):
        A, lab0 = tool.bridge_graph()
        lab = lab0.copy()
        tool.local_moving(A, lab, 1.0, np.random.default_rng(0))
        for seed in range(5):
            sub = tool.refine(A, lab, 1.0, 0.01, np.random.default_rng(seed))
            self.assertEqual(tool.disconnected_communities(A, sub), [])
            for s in np.unique(sub):
                self.assertEqual(len(np.unique(lab[sub == s])), 1)
            self.assertGreater(sub.max() + 1, lab.max() + 1)           # X and Y now separate

    def test_leiden_communities_always_connected(self):
        for seed in range(8):
            G = tool.random_noisy_graph(np.random.default_rng(seed), 100)
            lab = tool.leiden(G, 1.0, 0.01, np.random.default_rng(seed))
            self.assertEqual(tool.disconnected_communities(G, lab), [])

    def test_leiden_recovers_planted_and_matches_louvain_quality(self):
        for seed in range(5):
            A, truth = planted(seed)
            lab = tool.leiden(A, 1.0, 0.01, np.random.default_rng(seed))
            self.assertGreater(tool.ari(lab, truth), 0.95)
            lou, _ = tool.louvain(A, 1.0, np.random.default_rng(seed))
            self.assertGreater(tool.modularity(A, lab), tool.modularity(A, lou) - 0.02)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertEqual(out["constructed_bridge_example"]["disconnected_after_refinement"], 0)


if __name__ == "__main__":
    unittest.main()
