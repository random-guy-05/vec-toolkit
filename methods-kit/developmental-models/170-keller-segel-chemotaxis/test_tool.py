import unittest

import numpy as np

import tool


class ChemotaxisTests(unittest.TestCase):
    def test_equilibrium_and_mass_conservation(self):
        params = dict(dx=0.1, dt=0.002, steps=60, cell_diffusion=0.06,
                      signal_diffusion=0.08, sensitivity=0.3, secretion=0.6, decay=0.3)
        uniform = np.full(30, 1.5)
        pooled, signal = tool.evolve(uniform, 2 * uniform, **params)
        np.testing.assert_allclose(pooled, uniform)
        np.testing.assert_allclose(signal, 2 * uniform)
        for seed in range(3):
            density = np.random.default_rng(seed).uniform(0.75, 1.25, 30)
            final, _ = tool.evolve(density, 2 * uniform, **params)
            self.assertAlmostEqual(final.sum(), density.sum(), places=10)
            self.assertGreaterEqual(final.min(), 0)

    def test_cells_enter_high_signal_regions(self):
        x = np.linspace(0, 2 * np.pi, 60, endpoint=False)
        density, _ = tool.evolve(np.ones_like(x), 1 + np.cos(x), dx=x[1],
                                 dt=0.002, steps=100, cell_diffusion=0.1,
                                 signal_diffusion=0, sensitivity=0.4, secretion=0, decay=0)
        self.assertGreater(np.mean(density * np.cos(x)), 0.03)
