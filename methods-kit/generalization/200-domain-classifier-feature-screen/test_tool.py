import unittest

import numpy as np

from tool import _sample, feature_screen, joint_accuracy


class TestDomainFeatureScreen(unittest.TestCase):
    def test_increasing_and_decreasing_batch_markers_are_both_detected(self):
        batch = np.repeat(["a", "b"], 10)
        x = np.column_stack((batch == "b", batch == "a", np.ones(len(batch))))
        acc, flagged = feature_screen(x, batch, x, batch)
        np.testing.assert_allclose(acc, [1., 1., 0.5])
        np.testing.assert_array_equal(flagged, [True, True, False])

    def test_holdout_screen_detects_planted_technical_features(self):
        for seed in (1, 4, 7):
            rng = np.random.default_rng(seed)
            train, bt, st = _sample(rng, 600, False)
            val, bv, _ = _sample(rng, 500, False)
            test, bq, sq = _sample(rng, 500, False)
            _, drop = feature_screen(train, bt, val, bv)
            np.testing.assert_array_equal(np.flatnonzero(drop), [0, 1, 2])
            self.assertGreater(joint_accuracy(train, bt, test, bq), 0.88)
            self.assertLess(joint_accuracy(train[:, ~drop], bt, test[:, ~drop], bq), 0.60)
            self.assertGreater(joint_accuracy(train[:, ~drop], st, test[:, ~drop], sq), 0.88)
