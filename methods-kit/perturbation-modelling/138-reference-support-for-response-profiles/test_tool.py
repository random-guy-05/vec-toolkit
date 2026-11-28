import unittest

import numpy as np

import tool


class SubspaceDiagnosticTests(unittest.TestCase):
    def test_recovers_orthogonal_distance_under_rotations(self):
        for seed in (0, 7, 25):
            rng = np.random.default_rng(seed)
            direction = rng.normal(size=(5, 2))
            basis = np.linalg.qr(direction)[0]
            reference = np.array([-2, -1, 0, 1, 2])[:, None] * basis[:, 0]
            model = tool.fit_reference(reference, 1)
            along, off = tool.distances(model, [3 * basis[:, 0], basis[:, 0] + 2 * basis[:, 1]])
            np.testing.assert_allclose(along, [1, 0], atol=1e-10)
            np.testing.assert_allclose(off, [0, 2], atol=1e-10)
