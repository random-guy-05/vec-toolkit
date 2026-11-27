import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


def _setup(seed, k=4, n=60):
    rng = np.random.default_rng(seed)
    T = rng.normal(0, 1, (120, 3))
    A = [rng.normal(rng.normal(0, .5, 3), 1, (n, 3)) for _ in range(k)]
    r = np.array([tool.mmd2(a, T, 1.0) for a in A])
    return rng, T, A, r


class TestTrilateration(unittest.TestCase):
    def test_exact_for_concatenated_anchors(self):
        for seed in range(4):
            rng, T, A, r = _setup(seed)
            C = np.vstack([A[0], A[2]])   # mean embedding = (mu0 + mu2) / 2 exactly
            out = tool.trilaterate(tool.inner_products([C] + A, 1.0), r)
            self.assertAlmostEqual(out["estimate"], tool.mmd2(C, T, 1.0), places=7)
            self.assertLess(out["remainder_sq"], 1e-9)

    def test_candidate_equal_anchor(self):
        rng, T, A, r = _setup(5)
        out = tool.trilaterate(tool.inner_products([A[1]] + A, 1.0), r)
        self.assertAlmostEqual(out["estimate"], r[1], places=7)

    def test_bound_always_holds(self):
        for seed in range(8):
            rng, T, A, r = _setup(seed)
            C = rng.normal(rng.normal(0, .7, 3), 1.2, (60, 3))
            out = tool.trilaterate(tool.inner_products([C] + A, 1.0), r)
            true = tool.mmd2(C, T, 1.0)
            self.assertLessEqual(out["lower"] - 1e-9, true)
            self.assertGreaterEqual(out["upper"] + 1e-9, true)

    def test_weights_affine(self):
        rng, T, A, r = _setup(2)
        C = rng.normal(0, 1, (50, 3))
        w = tool.trilaterate(tool.inner_products([C] + A, 1.0), r)["weights"]
        self.assertAlmostEqual(sum(w), 1.0, places=8)


if __name__ == "__main__":
    unittest.main()
