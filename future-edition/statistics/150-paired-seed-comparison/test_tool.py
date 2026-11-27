import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_150", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestPaired(unittest.TestCase):
    def test_t_quantiles(self):
        self.assertAlmostEqual(tool.t_ppf_upper(0.05, 7), 2.364624, places=5)
        self.assertAlmostEqual(tool.t_two_sided_p(2.364624252, 7), 0.05, places=6)

    def test_sign_flip_exact_floor(self):
        a = np.zeros(5)
        b = np.array([1.0, 2, 3, 4, 5])
        self.assertAlmostEqual(tool.sign_flip_p(a, b), 2 / 32)

    def test_paired_beats_unpaired_when_difficulty_shared(self):
        for seed in (1, 2, 3):
            rng = np.random.default_rng(seed)
            hp = hu = 0
            for _ in range(150):
                a, b = tool.simulate_scores(rng)
                hp += tool.paired_t(a, b)["p"] < 0.05
                hu += tool.welch_p(a, b) < 0.05
            self.assertGreater(hp, hu + 40)

    def test_null_calibration(self):
        for seed in (4, 5):
            rng = np.random.default_rng(seed)
            rej = [tool.paired_t(*tool.simulate_scores(rng, gain=0.0))["p"] < 0.05 for _ in range(400)]
            self.assertLess(abs(np.mean(rej) - 0.05), 0.035)

    def test_ci_contains_mean_and_seeds_monotone(self):
        rng = np.random.default_rng(6)
        a, b = tool.simulate_scores(rng)
        r = tool.paired_t(a, b)
        self.assertLess(r["ci"][0], r["mean_diff"])
        self.assertGreater(r["ci"][1], r["mean_diff"])
        n1 = tool.seeds_needed(0.5, 0.6)
        n2 = tool.seeds_needed(0.25, 0.6)
        self.assertGreater(n2, 3 * n1)
        self.assertGreater(tool.seeds_needed(0.5, 2.04, paired=False), n1)


if __name__ == "__main__":
    unittest.main()
