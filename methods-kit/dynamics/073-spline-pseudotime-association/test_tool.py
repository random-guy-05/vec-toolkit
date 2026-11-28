import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_exact_linear_and_cubic_recovery(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            t = rng.uniform(-5, 5, 75)
            expressions = np.column_stack([t, t ** 3 - t, np.ones(len(t))])
            fit, explained, p = tool.association(t, expressions, rng, n_permutations=39)
            np.testing.assert_allclose(fit, expressions, atol=1e-9)
            np.testing.assert_allclose(explained, [1, 1, 0], atol=1e-12)
            np.testing.assert_allclose(p, [0.025, 0.025, 1])

    def test_changing_time_units_has_no_effect(self):
        rng = np.random.default_rng(0)
        t, y = rng.uniform(size=35), rng.normal(size=(35, 4))
        a = tool.association(t, y, np.random.default_rng(3), 19)
        b = tool.association(5 * t + 7, y, np.random.default_rng(3), 19)
        for left, right in zip(a, b):
            np.testing.assert_allclose(left, right)
