import unittest

import numpy as np

import tool


class DifferentialCorrelationTests(unittest.TestCase):
    def test_adjustment_by_hand(self):
        np.testing.assert_allclose(tool.adjusted_pvalues(np.array([0.06, 0.01, 0.04])),
                                   [0.06, 0.03, 0.06])

    def test_switch_is_detected_and_inverts_when_group_order_changes(self):
        for seed in (2, 7, 27):
            a, b = tool.simulate(seed)
            pairs, _, _, z, q = tool.compare(a, b)
            np.testing.assert_array_equal(pairs[np.argmin(q)], [0, 1])
            self.assertLess(q[0], 1e-10)
            np.testing.assert_allclose(tool.compare(b, a)[3], -z)
