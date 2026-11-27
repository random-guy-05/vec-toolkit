import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_154", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestRatchet(unittest.TestCase):
    def test_noise_free_reports_truth(self):
        rng = np.random.default_rng(0)
        for p in tool.POLICIES:
            rep, true, _ = tool.simulate_tuning(rng, p, noise_sd=0.0)
            self.assertAlmostEqual(rep, true, places=12)
            self.assertGreaterEqual(true, 0.0)

    def test_naive_overstates_most(self):
        for seed in (1, 2, 3):
            rng = np.random.default_rng(seed)
            s = {p: tool.summarise(rng, p, runs=200) for p in tool.POLICIES}
            self.assertGreater(s["naive_ratchet"]["overstatement"], 0.5)
            self.assertLess(s["margin"]["overstatement"], s["naive_ratchet"]["overstatement"])
            self.assertLess(s["averaged"]["overstatement"], s["naive_ratchet"]["overstatement"])
            self.assertGreater(s["margin"]["mean_true_gain"], s["reevaluate_incumbent"]["mean_true_gain"])

    def test_eval_accounting(self):
        rng = np.random.default_rng(4)
        self.assertEqual(tool.simulate_tuning(rng, "naive_ratchet", n_iter=10)[2], 11)
        self.assertEqual(tool.simulate_tuning(rng, "averaged", n_iter=10, repeats=3)[2], 61)


if __name__ == "__main__":
    unittest.main()
