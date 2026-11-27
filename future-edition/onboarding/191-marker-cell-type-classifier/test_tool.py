import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

SEEDS = [0, 1, 2, 3]


class TestMarkers(unittest.TestCase):
    def test_more_markers_help(self):
        for s in SEEDS:
            r = tool.run(s)["accuracy_vs_markers_per_type(depth_200)"]
            self.assertGreater(r["5"], r["1"])
            self.assertGreater(r["5"], 0.9)

    def test_depth_helps(self):
        for s in SEEDS:
            r = tool.run(s)["accuracy_vs_counts_per_cell(5_markers)"]
            self.assertGreater(r["1000"], r["50"])

    def test_threshold_tradeoff(self):
        for s in SEEDS:
            r = tool.run(s)["threshold_tradeoff(5_markers,depth_200)"]
            self.assertLessEqual(r["0.0"]["novel_left_unassigned"], r["1.0"]["novel_left_unassigned"])
            self.assertLessEqual(r["0.0"]["unassigned_known"], r["1.0"]["unassigned_known"])
            self.assertGreater(r["0.5"]["novel_left_unassigned"], 0.6)
            self.assertGreater(r["0.5"]["novel_left_unassigned"], r["0.0"]["novel_left_unassigned"] + 0.3)

    def test_permutation_equivariance(self):
        rng = np.random.default_rng(0)
        X, lab, mk = tool.simulate(rng, n_cells=300)
        p = rng.permutation(300)
        np.testing.assert_array_equal(tool.classify(X, mk)[p], tool.classify(X[p], mk))

    def test_perfect_marker_cells(self):
        X = np.zeros((4, 10), int)
        X[:, 9] = 5
        X[0, 0] = X[1, 0] = 50
        X[2, 1] = X[3, 1] = 50
        lab = tool.classify(X, {0: np.array([0]), 1: np.array([1])}, min_score=0.0)
        np.testing.assert_array_equal(lab, [0, 0, 1, 1])


if __name__ == "__main__":
    unittest.main()
