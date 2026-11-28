import unittest

import numpy as np

import tool


class MechanismTests(unittest.TestCase):
    def test_known_weighted_pool(self):
        x, y = tool.fit_monotone([0, 1, 1, 2], [0, 6, 6, 2], [1, 1, 2, 1])
        np.testing.assert_allclose(x, [0, 1, 2])
        np.testing.assert_allclose(y, [0, 5, 5])
        np.testing.assert_allclose(tool.predict_time([-1, 0.5, 3], x, y), [0, 2.5, 5])

    def test_monotone_noiseless_function_is_fixed_and_order_invariant(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            t = rng.uniform(size=50)
            y = np.exp(t)
            x, fit = tool.fit_monotone(t, y)
            np.testing.assert_allclose(fit, np.exp(x))
            a, b = tool.fit_monotone(t[::-1], y[::-1])
            np.testing.assert_allclose(a, x)
            np.testing.assert_allclose(b, fit)
