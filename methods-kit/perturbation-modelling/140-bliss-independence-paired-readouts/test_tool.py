import unittest

import numpy as np

import tool


class BlissTests(unittest.TestCase):
    def test_boundary_and_symmetry(self):
        np.testing.assert_allclose(tool.bliss_expected([0, 1, 0.5], [0.6, 0.2, 0.5]), [0.6, 1, 0.75])
        self.assertEqual(tool.bliss_expected(0.2, 0.4), tool.bliss_expected(0.4, 0.2))

    def test_paired_known_excess(self):
        for seed in (1, 7, 53):
            rng = np.random.default_rng(seed)
            a, b = rng.uniform(0, 0.4, size=(2, 40))
            combined = tool.bliss_expected(a, b) + 0.11
            mean, interval = tool.paired_excess(np.column_stack((a, b, combined)), rng)
            self.assertAlmostEqual(mean, 0.11)
            np.testing.assert_allclose(interval, [0.11, 0.11])
