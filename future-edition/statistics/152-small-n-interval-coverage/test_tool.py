import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_152", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)

normal = tool.SAMPLERS["normal"][0]


class TestCoverage(unittest.TestCase):
    def test_t_crit_reference(self):
        self.assertAlmostEqual(tool.t_crit(0.95, 2), 4.302653, places=5)
        self.assertAlmostEqual(tool.t_crit(0.95, 4), 2.776445, places=5)

    def test_t_holds_z_and_bootstrap_undercover_at_n3(self):
        for seed in (1, 2):
            rng = np.random.default_rng(seed)
            ct, _ = tool.coverage(tool.t_interval, normal, 0.0, 3, 2500, rng)
            cz, _ = tool.coverage(tool.z_interval, normal, 0.0, 3, 2500, rng)
            cb, _ = tool.coverage(tool.percentile_bootstrap, normal, 0.0, 3, 1000, rng)
            self.assertAlmostEqual(ct, 0.95, delta=0.02)
            self.assertLess(cz, 0.9)
            self.assertLess(cb, 0.85)

    def test_min_max_closed_form(self):
        for n in (3, 5):
            c, _ = tool.coverage(tool.min_max, normal, 0.0, n, 4000, np.random.default_rng(n))
            self.assertAlmostEqual(c, 1 - 2 * 0.5 ** n, delta=0.025)

    def test_bootstrap_improves_with_n(self):
        rng = np.random.default_rng(3)
        c3, _ = tool.coverage(tool.percentile_bootstrap, normal, 0.0, 3, 800, rng)
        c20, _ = tool.coverage(tool.percentile_bootstrap, normal, 0.0, 20, 800, rng)
        self.assertGreater(c20, c3 + 0.1)


if __name__ == "__main__":
    unittest.main()
