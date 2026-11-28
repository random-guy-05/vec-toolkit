import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestBranches(unittest.TestCase):
    def test_y_shape_junction_recovered(self):
        for seed in range(6):
            rng = np.random.default_rng(seed)
            X, junction = tool.y_shape(300, rng)
            adj = tool.knn_graph(X, 10)
            res = tool.find_tips_and_branches(adj, int(np.argmin(X[:, 1])))
            self.assertEqual(len(res["tips"]), 2)
            self.assertEqual(len(res["branch_points"]), 1)
            self.assertLess(np.linalg.norm(X[res["branch_points"][0]] - junction), 0.2)
            # the tips are the far ends of the two arms
            for t in res["tips"]:
                self.assertGreater(np.linalg.norm(X[t]), 0.8)

    def test_root_at_arm_end_finds_same_junction(self):
        rng = np.random.default_rng(1)
        X, junction = tool.y_shape(300, rng)
        adj = tool.knn_graph(X, 10)
        res = tool.find_tips_and_branches(adj, int(np.argmax(X[:, 0])))
        self.assertEqual(len(res["branch_points"]), 1)
        self.assertLess(np.linalg.norm(X[res["branch_points"][0]] - junction), 0.2)

    def test_comb_two_junctions(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X, jc = tool.comb_shape(250, rng)
            res = tool.find_tips_and_branches(tool.knn_graph(X, 10), int(np.argmin(X[:, 0])))
            B = X[res["branch_points"]]
            self.assertEqual(len(B), 2)
            for j in jc:
                self.assertLess(np.min(np.linalg.norm(B - j, axis=1)), 0.25)

    def test_no_branch_on_a_line(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            L = np.c_[np.sort(rng.random(400)) * 3, rng.normal(0, 0.03, 400)]
            res = tool.find_tips_and_branches(tool.knn_graph(L, 10), 0)
            self.assertEqual(res["branch_points"], [])
            self.assertEqual(len(res["tips"]), 1)

    def test_dijkstra_on_path_graph(self):
        adj = [[(1, 1.0)], [(0, 1.0), (2, 2.0)], [(1, 2.0), (3, 0.5)], [(2, 0.5)]]
        d, p = tool.dijkstra(adj, [0])
        np.testing.assert_allclose(d, [0, 1, 3, 3.5])
        self.assertEqual(list(p), [-1, 0, 1, 2])
        d2, _ = tool.dijkstra(adj, [0, 3])
        np.testing.assert_allclose(d2, [0, 1, 0.5, 0])

    def test_min_branch_suppresses_short_spurs(self):
        rng = np.random.default_rng(2)
        X, _ = tool.y_shape(300, rng)
        adj = tool.knn_graph(X, 10)
        root = int(np.argmin(X[:, 1]))
        strict = tool.find_tips_and_branches(adj, root, min_branch_frac=0.9)
        self.assertEqual(len(strict["branch_points"]), 0)

if __name__ == "__main__":
    unittest.main()
