import unittest

import numpy as np

import tool


class SketchTests(unittest.TestCase):
    def test_one_draw_per_occupied_box_and_no_duplicates(self):
        points = np.repeat([[0, 0], [0, 1], [1, 0], [1, 1]], [90, 7, 2, 1], axis=0)
        for seed in range(3):
            indices = tool.sketch(points, 4, 2, np.random.default_rng(seed))
            self.assertEqual(np.unique(points[indices], axis=0).shape[0], 4)
            complete = tool.sketch(points, len(points), 2, np.random.default_rng(seed))
            np.testing.assert_array_equal(np.sort(complete), np.arange(len(points)))

    def test_translation_does_not_change_selection(self):
        points = np.repeat([[0, 0], [0, 1], [1, 1]], [17, 4, 6], axis=0)
        first = tool.sketch(points, 12, 3, np.random.default_rng(2))
        shifted = tool.sketch(points + [3, -8], 12, 3, np.random.default_rng(2))
        np.testing.assert_array_equal(first, shifted)
