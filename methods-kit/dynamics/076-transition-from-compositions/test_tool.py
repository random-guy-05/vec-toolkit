import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_projection_matches_hand_example(self):
        np.testing.assert_allclose(tool.project_simplex([2, 2, -1]), [0.5, 0.5, 0])

    def test_recovery_under_full_rank_and_unit_mass(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            stay = 0.75 + 0.1 * rng.random()
            p = np.array([[stay, 1 - stay], [0.1, 0.9]])
            trajectory = [np.array([0.98, 0.02])]
            for _ in range(15):
                trajectory.append(trajectory[-1] @ p)
            fit, rank, error = tool.estimate_transition(trajectory)
            np.testing.assert_allclose(fit, p, atol=1e-7)
            np.testing.assert_allclose(fit.sum(axis=1), 1)
            self.assertEqual(rank, 2)
            self.assertLess(error, 1e-7)

    def test_stationary_composition_does_not_identify_matrix(self):
        _, rank, _ = tool.estimate_transition(np.full((7, 3), 1 / 3))
        self.assertEqual(rank, 1)
