import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_uniform_and_certain_limits(self):
        for k in range(2, 7):
            p = np.vstack([np.full(k, 1 / k), np.eye(k)[0]])
            np.testing.assert_allclose(tool.entropy(p), [1, 0])

    def test_entropy_decreases_from_midpoint_and_is_permutation_invariant(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            shift = rng.normal(size=(1, 2))
            centers = np.array([[-2, 0], [2, 0]]) + shift
            x = np.column_stack([np.linspace(0, 2, 12), np.zeros(12)]) + shift
            posterior = tool.soft_assign(x, centers, 1.0)
            self.assertTrue(np.all(np.diff(tool.entropy(posterior)) < 0))
            np.testing.assert_allclose(posterior, tool.soft_assign(x, centers[::-1], 1.0)[:, ::-1])
