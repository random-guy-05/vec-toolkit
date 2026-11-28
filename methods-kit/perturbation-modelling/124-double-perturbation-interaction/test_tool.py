import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_124_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestInteraction(unittest.TestCase):
    def test_noiseless_recovery_is_exact(self):
        rng = np.random.default_rng(0)
        dA, dB = rng.normal(size=100), rng.normal(size=100)
        c1, c2, r2, res = tool.fit_pair(dA, dB, 1.7 * dA - 0.4 * dB)
        self.assertAlmostEqual(c1, 1.7, places=10)
        self.assertAlmostEqual(c2, -0.4, places=10)
        self.assertAlmostEqual(r2, 1.0, places=10)
        self.assertLess(np.abs(res).max(), 1e-10)

    def test_scenarios_classified_over_seeds(self):
        for seed in range(6):
            rng = np.random.default_rng(seed)
            for sc in tool.SCENARIOS:
                dA, dB, dAB = tool.simulate_pair(rng, sc)
                c1, c2, r2, _ = tool.fit_pair(dA, dB, dAB)
                want = {"synergy": "synergistic", "neomorphic": "neomorphic (new response)"}.get(sc, sc)
                self.assertEqual(tool.classify_pair(c1, c2, r2), want, (seed, sc))

    def test_additive_coefficients_near_one_and_magnitude_near_zero(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            dA, dB, dAB = tool.simulate_pair(rng, "additive")
            c1, c2, r2, _ = tool.fit_pair(dA, dB, dAB)
            self.assertAlmostEqual(c1, 1.0, delta=0.05)
            self.assertAlmostEqual(c2, 1.0, delta=0.05)
            self.assertLess(tool.interaction_magnitude(dA, dB, dAB), 0.2)

    def test_bootstrap_se_shrinks_with_more_genes(self):
        def se(P, seed):
            rng = np.random.default_rng(seed)
            dA, dB = rng.normal(size=P), rng.normal(size=P)
            dAB = dA + dB + rng.normal(0, 0.5, P)
            return tool.bootstrap_se(dA, dB, dAB, rng=np.random.default_rng(1))[0]
        self.assertGreater(np.mean([se(100, s) for s in range(5)]), 1.6 * np.mean([se(900, s) for s in range(5)]))

    def test_interaction_magnitude_scales(self):
        rng = np.random.default_rng(1)
        dA, dB = rng.normal(size=50), rng.normal(size=50)
        self.assertAlmostEqual(tool.interaction_magnitude(dA, dB, 1.5 * (dA + dB)), 0.5, places=10)


if __name__ == "__main__":
    unittest.main()
