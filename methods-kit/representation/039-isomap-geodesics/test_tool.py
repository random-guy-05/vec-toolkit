import unittest

import numpy as np

import tool


class IsomapTests(unittest.TestCase):
    def test_line_geodesics_and_embedding(self):
        for seed in range(3):
            z = np.cumsum(np.random.default_rng(seed).uniform(0.4, 0.6, 25))
            points = np.column_stack((z, np.ones_like(z) * (seed + 4)))
            expected = abs(z[:, None] - z[None, :])
            np.testing.assert_allclose(tool.geodesic_distances(points, 2), expected)
            one = tool.isomap(points, 2, 1)[:, 0]
            np.testing.assert_allclose(abs(one[:, None] - one[None, :]), expected, atol=1e-10)

    def test_shortcuts_shorten_folded_paths(self):
        result = tool.run_demo(7)
        rows = result["by_neighbour_count"]
        self.assertGreater(rows["2"]["graph_distance_between_ends"], 0.9 * result["intrinsic_path_length"])
        self.assertLess(rows["15"]["graph_distance_between_ends"], 0.1 * result["intrinsic_path_length"])

    def test_disconnected_graph_reports_infinite_distances(self):
        points = np.array([[0], [1], [100], [101]])
        self.assertTrue(np.isinf(tool.geodesic_distances(points, 1)[0, 3]))
        with self.assertRaises(ValueError):
            tool.isomap(points, 1)
