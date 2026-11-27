import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_147", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestPseudoreplication(unittest.TestCase):
    def test_t_distribution_known_values(self):
        self.assertAlmostEqual(tool.t_two_sided_p(2.228138852, 10), 0.05, places=6)
        self.assertAlmostEqual(tool.t_two_sided_p(12.7062047, 1), 0.05, places=6)
        self.assertAlmostEqual(tool.t_two_sided_p(1.959963985, 1e7), 0.05, places=5)

    def test_cell_level_inflated_pseudobulk_calibrated(self):
        for seed in (1, 2):
            rng = np.random.default_rng(seed)
            r = tool.rejection_rates(rng, 0.3, reps=150)
            self.assertGreater(r["cell_level_mwu"], 0.4)
            self.assertGreater(r["cell_level_welch"], 0.4)
            self.assertLess(r["pseudobulk_welch"], 0.11)
            self.assertLess(r["specimen_permutation"], 0.11)
            r0 = tool.rejection_rates(rng, 0.0, reps=150)
            self.assertLess(r0["cell_level_welch"], 0.11)

    def test_icc_and_design_effect(self):
        est = []
        for seed in range(4):
            rng = np.random.default_rng(seed)
            v, c, s = tool.simulate(rng, specimens=20, cells=100, specimen_sd=0.5)
            est.append(tool.icc_oneway(v, s))
        self.assertAlmostEqual(np.mean(est), 0.25 / 1.25, delta=0.06)
        self.assertEqual(tool.design_effect(1, 0.7), 1.0)
        self.assertAlmostEqual(tool.design_effect(101, 0.1), 11.0)

    def test_exact_permutation_floor(self):
        p = tool.specimen_permutation_p(np.array([0, 0, 0, 0.0]), np.array([5, 6, 7, 8.0]))
        self.assertAlmostEqual(p, 2 / 70)


if __name__ == "__main__":
    unittest.main()
