import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_142", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestMWUvsMean(unittest.TestCase):
    def test_auc_is_probability_of_superiority(self):
        rng = np.random.default_rng(0)
        x = rng.integers(0, 3, 50).astype(float)
        y = rng.integers(0, 4, 40).astype(float)
        auc, _ = tool.mann_whitney_u(x, y)
        direct = np.mean(x[:, None] > y[None, :]) + 0.5 * np.mean(x[:, None] == y[None, :])
        self.assertAlmostEqual(auc, direct, places=12)

    def test_class_behaviour_across_seeds(self):
        for seed in (1, 2, 3):
            rng = np.random.default_rng(seed)
            x, y, lab = tool.simulate_panel(rng, n=400, genes_per_class=25)
            r = tool.de_calls(x, y)
            shape, outl, null, shift = (lab == c for c in ("shape", "outlier", "null", "shift"))
            # shape change: ranks move, means do not
            self.assertGreater(r["mwu_bh"][shape].mean(), 0.9)
            self.assertLess(r["combined"][shape].mean(), 0.1)
            self.assertLess(abs(r["delta"][shape].mean()), 0.05)
            # outlier-driven mean: delta passes, ranks mostly do not
            self.assertGreater(r["delta_only"][outl].mean(), 0.7)
            self.assertLess(r["mwu_bh"][outl].mean(), 0.5)
            # pure shift: both
            self.assertGreater(r["combined"][shift].mean(), 0.95)
            self.assertLess(r["combined"][null].mean(), 0.05)

    def test_bh_monotone(self):
        p = np.random.default_rng(4).random(100)
        q = tool.bh_adjust(p)
        o = np.argsort(p)
        self.assertTrue(np.all(np.diff(q[o]) >= -1e-15))
        self.assertTrue(np.all(q >= p))


if __name__ == "__main__":
    unittest.main()
