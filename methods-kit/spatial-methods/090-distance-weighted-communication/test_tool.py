import unittest

import numpy as np

from tool import decay_weights, fit_range, pairwise_distances, received_signal


class TestCommunication(unittest.TestCase):
    def test_receiver_signal_agrees_with_pairwise_sum(self):
        coords = np.array([[0., 0.], [1., 0.], [3., 0.]])
        weights = decay_weights(pairwise_distances(coords), 2.)
        ligand = np.array([[2.], [5.], [99.]])
        senders = np.array([True, True, False])
        expected = [5 * np.exp(-0.5), 2 * np.exp(-0.5),
                    2 * np.exp(-1.5) + 5 * np.exp(-1.)]
        np.testing.assert_allclose(received_signal(weights, ligand, senders)[:, 0], expected)
        np.testing.assert_array_equal(weights.diagonal(), 0.)

    def test_range_can_be_recovered_from_spatial_response(self):
        for seed in (2, 7, 13):
            rng = np.random.default_rng(seed)
            distances = pairwise_distances(rng.random((35, 2)))
            ligand = rng.uniform(0.5, 2., len(distances))
            receptor = rng.uniform(0.5, 2., len(distances))
            target = 4 + receptor * (decay_weights(distances, 0.15) @ ligand)
            best, r2 = fit_range(distances, ligand, receptor, target, [0.05, 0.15, 0.4])
            self.assertEqual(best, 0.15)
            self.assertAlmostEqual(r2[1], 1.)
