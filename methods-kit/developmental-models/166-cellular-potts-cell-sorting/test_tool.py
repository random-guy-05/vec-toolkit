import unittest

import numpy as np

import tool


class CellularPottsTests(unittest.TestCase):
    def test_zero_temperature_never_raises_energy(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            grid, types = tool.init_grid(rng, 4, 3)
            adhesion = tool.adhesion_matrix(1.5, 6)
            updated, history = tool.run_mcs(grid, types, adhesion, 1.0, 9, 0, 55, rng, record_every=1)
            self.assertTrue(np.all(np.diff([sample[1] for sample in history]) <= 1e-10))
            self.assertLess(history[-1][1], history[0][1])
            self.assertEqual(updated.size, grid.size)
            self.assertEqual(np.bincount(updated.ravel(), minlength=len(types)).sum(), grid.size)
            np.testing.assert_equal(history[-1][1], tool.total_energy(updated, types, adhesion, 1.0, 9))

    def test_differential_adhesion_reduces_heterotypic_contacts(self):
        for seed in range(3):
            grid, types = tool.init_grid(np.random.default_rng(seed), 5, 4)
            sorted_grid, _ = tool.run_mcs(grid, types, tool.adhesion_matrix(2, 8), 2, 16, 3, 130,
                                          np.random.default_rng(seed + 50))
            neutral_grid, _ = tool.run_mcs(grid, types, tool.adhesion_matrix(2, 2), 2, 16, 3, 130,
                                           np.random.default_rng(seed + 50))
            self.assertLess(tool.heterotypic_fraction(sorted_grid, types),
                            tool.heterotypic_fraction(neutral_grid, types) - 0.12)
