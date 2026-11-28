import unittest

import numpy as np

from tool import block_folds, blocked_splits, evaluate


class TestBlockedValidation(unittest.TestCase):
    def test_whole_slabs_and_buffers(self):
        x = np.arange(31.)
        coords = np.column_stack((x, x * 0))
        folds = block_folds(coords, 3)
        self.assertEqual(np.unique(folds).tolist(), [0, 1, 2])
        self.assertTrue(np.all(np.diff(folds) >= 0))
        held = []
        for train, test in blocked_splits(coords, folds, buffer=2.):
            held.extend(test)
            self.assertTrue(np.all(np.abs(x[train, None] - x[test]) > 2.))
            self.assertEqual(len(np.unique(folds[test])), 1)
        np.testing.assert_array_equal(sorted(held), np.arange(len(x)))

    def test_blocking_reduces_access_to_nearby_training_cells(self):
        for seed in (2, 7, 12):
            rng = np.random.default_rng(seed)
            coords = rng.uniform(0, 1, (300, 2))
            y = np.sin(7 * np.pi * coords[:, 0])
            folds = block_folds(coords, 5)
            blocked = evaluate(coords, y, folds, buffer=0.07)
            random = evaluate(coords, y, rng.permutation(len(y)) % 5)
            self.assertGreater(blocked["median_nearest_training_distance"],
                               random["median_nearest_training_distance"] + 0.02)
            self.assertGreater(blocked["rmse"], random["rmse"])
