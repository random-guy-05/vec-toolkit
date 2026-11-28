import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_eigenvectors_and_stationary_density_satisfy_chain(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            weights = rng.uniform(size=(6, 6))
            weights += weights.T.copy()
            ev, u, p = tool.reversible_spectrum(weights)
            transition = weights / weights.sum(axis=1, keepdims=True)
            np.testing.assert_allclose(transition @ u, u * ev, atol=1e-10)
            np.testing.assert_allclose(p @ transition, p)

    def test_slow_mode_recovers_two_weakly_linked_blocks(self):
        for seed in range(4):
            result = tool.run_demo(seed)
            self.assertTrue(result["matches_blocks"])
            self.assertGreater(result["leading_eigenvalues"][1], 0.98)
            self.assertLess(result["mean_one_step_escape_max_group"], 0.01)
