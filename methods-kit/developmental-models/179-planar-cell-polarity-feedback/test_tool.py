import unittest

import numpy as np

import tool


class PlanarAlignmentTests(unittest.TestCase):
    def test_local_alignment_and_rotation_equivariance(self):
        for seed in range(3):
            start = np.random.default_rng(seed).normal(0, 0.55, 24)
            final = tool.evolve(start, 1.0, 0.0, 0, 0.1, 160)
            self.assertGreater(abs(tool.alignment(final)), abs(tool.alignment(start)))
            offset = 1.57
            shifted = tool.evolve(start + offset, 1.0, 0.2, offset, 0.1, 160)
            unshifted = tool.evolve(start, 1.0, 0.2, 0.0, 0.1, 160)
            np.testing.assert_allclose(np.exp(1j * shifted),
                                       np.exp(1j * (unshifted + offset)), atol=1e-12)

    def test_common_orientation_is_fixed_without_cue(self):
        start = np.full(12, 1.2)
        np.testing.assert_allclose(tool.evolve(start, 1, 0, 0, 0.05, 50), start)
