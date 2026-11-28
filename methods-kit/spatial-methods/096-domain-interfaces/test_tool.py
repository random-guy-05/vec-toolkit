import unittest

import numpy as np

from tool import contact_lengths, interfaces


class TestInterfaces(unittest.TestCase):
    def test_straight_boundary_anisotropic_spacing(self):
        labels = np.tile([3, 3, 7], (4, 1))
        midpoints, pairs, lengths = interfaces(labels, (0.75, 2.))
        np.testing.assert_allclose(midpoints[:, 1], 3.)
        np.testing.assert_allclose(lengths, 0.75)
        np.testing.assert_array_equal(pairs, [[3, 7]] * 4)
        self.assertEqual(contact_lengths(labels, (0.75, 2.)), {(3, 7): 3.})

    def test_island_perimeter_and_label_invariance(self):
        for seed in (1, 7, 17):
            background, island = np.random.default_rng(seed).choice(30, size=2, replace=False)
            labels = np.full((6, 8), background)
            labels[1:4, 2:6] = island
            lengths = contact_lengths(labels, (2., 0.5))
            self.assertEqual(lengths, {tuple(sorted((background, island))): 2 * (3 * 2 + 4 * 0.5)})
        self.assertEqual(contact_lengths(np.ones((3, 3))), {})
