import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_144", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestStorey(unittest.TestCase):
    def test_all_null_pi0_near_one(self):
        for seed in range(5):
            p = np.random.default_rng(seed).random(3000)
            self.assertGreater(tool.storey_pi0(p, 0.5), 0.92)

    def test_closed_form(self):
        p = np.r_[np.zeros(30) + 1e-6, np.linspace(0.01, 0.99, 70)]
        # p > 0.5: values among the uniform grid above 0.5
        expected = np.mean(p > 0.5) / 0.5
        self.assertAlmostEqual(tool.storey_pi0(p, 0.5), min(1.0, expected))

    def test_conservative_and_better_than_bh_count(self):
        ests, bh = [], []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            p, nn = tool.simulate_pvalues(rng)
            ests.append(tool.storey_pi0(p, 0.5) - (1 - nn.mean()))
            n_est = p.size * (1 - tool.storey_pi0(p, 0.5))
            n_bh = np.sum(tool.bh_adjust(p) < 0.05)
            self.assertLess(abs(n_est - nn.sum()), abs(n_bh - nn.sum()))
        self.assertGreater(np.mean(ests), -0.01)  # biased upward (conservative) on average

    def test_storey_q_le_bh(self):
        rng = np.random.default_rng(3)
        p, _ = tool.simulate_pvalues(rng)
        pi0, lam = tool.storey_pi0_bootstrap(p, rng, n_boot=50)
        self.assertTrue(0 < pi0 <= 1 and 0 < lam < 1)
        self.assertTrue(np.all(tool.storey_q(p, pi0) <= tool.bh_adjust(p) + 1e-12))


if __name__ == "__main__":
    unittest.main()
