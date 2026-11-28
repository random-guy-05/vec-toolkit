import unittest

import numpy as np

from tool import transport


class TestTransport(unittest.TestCase):
    def test_constant_cost_gives_independent_matching(self):
        a = [0.2, 0.8]
        b = [0.3, 0.1, 0.6]
        np.testing.assert_allclose(transport(np.full((2, 3), 19.), 0.1, a, b), np.outer(a, b))

    def test_matching_cost_and_margins(self):
        for seed in (1, 4, 7):
            order = np.random.default_rng(seed).permutation(8)
            cost = (order[:, None] != np.arange(8)).astype(float)
            p = transport(cost, 0.12)
            np.testing.assert_allclose(p.sum(axis=1), 1 / 8)
            np.testing.assert_allclose(p.sum(axis=0), 1 / 8)
            np.testing.assert_array_equal(p.argmax(axis=1), order)
            self.assertLess(np.sum(p * cost), 0.01)
