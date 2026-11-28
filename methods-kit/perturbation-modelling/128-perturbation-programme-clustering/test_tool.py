import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_128_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestProgrammeClustering(unittest.TestCase):
    def test_ari_known_values(self):
        self.assertAlmostEqual(tool.adjusted_rand([0, 0, 1, 1], [1, 1, 0, 0]), 1.0)
        self.assertAlmostEqual(tool.adjusted_rand([0, 0, 1, 1], [0, 1, 0, 1]), -0.5)
        rng = np.random.default_rng(0)
        v = [tool.adjusted_rand(rng.integers(0, 3, 90), rng.integers(0, 3, 90)) for _ in range(200)]
        self.assertAlmostEqual(float(np.mean(v)), 0.0, delta=0.02)

    def test_recovers_programmes_and_k(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            E, lab = tool.simulate(rng, n_inactive=0)
            D = tool.correlation_distance(E)
            self.assertEqual(tool.choose_k(D), 3)
            self.assertGreater(tool.adjusted_rand(tool.average_linkage(D, 3), lab), 0.95)

    def test_quality_falls_with_noise(self):
        def ari(strength):
            return np.mean([tool.adjusted_rand(tool.average_linkage(tool.correlation_distance(
                tool.simulate(np.random.default_rng(s), strength=strength, n_inactive=0)[0]), 3),
                tool.simulate(np.random.default_rng(s), strength=strength, n_inactive=0)[1]) for s in range(8)])
        a = [ari(0.4), ari(1.0), ari(2.5)]
        self.assertLess(a[0], a[1])
        self.assertLess(a[1], a[2] + 1e-9)
        self.assertGreater(a[2], 0.95)

    def test_inactive_filter(self):
        missed_active, caught_inactive = 0, 0
        for seed in range(5):
            rng = np.random.default_rng(seed)
            E, lab = tool.simulate(rng)
            act = tool.active_mask(E, 1.0)
            missed_active += int((~act & (lab >= 0)).sum())
            caught_inactive += int((~act & (lab < 0)).sum())
        self.assertEqual(caught_inactive, 50)
        self.assertLessEqual(missed_active, 5)       # of 225 genuinely active perturbations

    def test_sign_blind_merges_opposite_members(self):
        rng = np.random.default_rng(1)
        E, lab = tool.simulate(rng, flip=True, n_inactive=0)
        ks = tool.choose_k(tool.correlation_distance(E))
        kb = tool.choose_k(tool.correlation_distance(E, use_abs=True))
        self.assertEqual(ks, 4)
        self.assertEqual(kb, 3)

    def test_average_linkage_matches_two_point_clusters(self):
        X = np.array([0.0, 0.1, 5.0, 5.2, 10.0])
        D = np.abs(X[:, None] - X[None, :])
        lab = tool.average_linkage(D, 3)
        self.assertEqual(lab[0], lab[1])
        self.assertEqual(lab[2], lab[3])
        self.assertEqual(len(set(lab)), 3)


if __name__ == "__main__":
    unittest.main()
