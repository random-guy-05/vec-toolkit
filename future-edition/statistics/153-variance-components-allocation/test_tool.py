import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_153", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestVarianceComponents(unittest.TestCase):
    def test_estimators_unbiased_on_average(self):
        for seed in (1, 2):
            rng = np.random.default_rng(seed)
            est = [tool.variance_components(tool.simulate_grid(rng, 10, 5, 1.0, 0.7)) for _ in range(400)]
            self.assertAlmostEqual(np.mean([e["msw"] for e in est]), 0.49, delta=0.02)
            # untruncated estimator is unbiased; truncation only adds a little upward bias here
            raw = np.mean([(e["msb"] - e["msw"]) / 5 for e in est])
            self.assertAlmostEqual(raw, 1.0, delta=0.08)

    def test_se_formula_matches_simulation(self):
        rng = np.random.default_rng(3)
        for t, s in ((3, 8), (12, 2)):
            sims = np.array([tool.simulate_grid(rng, t, s, 1.5, 0.5).mean() for _ in range(3000)])
            self.assertAlmostEqual(sims.std() / tool.se_of_mean(2.25, 0.25, t, s), 1.0, delta=0.06)

    def test_allocation_rules(self):
        self.assertEqual(tool.best_allocation(48, 2.25, 0.25, 0.0)["seeds"], 1)
        b = tool.best_allocation(100, 0.25, 1.0, 16.0)
        self.assertGreater(b["seeds"], 1)
        self.assertAlmostEqual(b["continuous_optimum_seeds"], 8.0)
        self.assertLessEqual(b["truths"] * (16 + b["seeds"]), 100)

    def test_no_truth_variance_gives_zero_icc(self):
        rng = np.random.default_rng(4)
        icc = np.mean([tool.variance_components(tool.simulate_grid(rng, 8, 8, 0.0, 1.0))["icc"] for _ in range(200)])
        self.assertLess(icc, 0.05)


if __name__ == "__main__":
    unittest.main()
