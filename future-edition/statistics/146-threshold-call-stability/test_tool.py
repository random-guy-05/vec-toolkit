import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_146", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestCallStability(unittest.TestCase):
    def test_simulated_mean_difference_is_exact_in_expectation(self):
        rng = np.random.default_rng(0)
        d = np.array([0.0, 0.25, 0.5])
        x, y = tool.simulate(rng, d, n=40000)
        self.assertTrue(np.allclose(y.mean(0) - x.mean(0), d, atol=0.03))

    def test_frequency_tracks_threshold(self):
        for seed in (1, 2, 3):
            rng = np.random.default_rng(seed)
            d = np.r_[np.zeros(10), np.full(10, 0.25), np.full(10, 0.5), np.linspace(0, 0.5, 30)]
            x, y = tool.simulate(rng, d)
            f = tool.call_frequency(x, y, rng, n_boot=25)
            self.assertLess(f[:10].mean(), 0.1)
            self.assertGreater(f[20:30].mean(), 0.9)
            self.assertTrue(0.15 < f[10:20].mean() < 0.85)

    def test_replicates_disagree_mostly_at_boundary(self):
        js, jx = [], []
        for seed in (4, 5, 6):
            rng = np.random.default_rng(seed)
            d = np.linspace(0, 0.5, 100)
            a = tool.de_calls(*tool.simulate(rng, d))
            b = tool.de_calls(*tool.simulate(rng, d))
            far = np.abs(d - 0.25) > 0.08
            js.append(tool.jaccard(a, b))
            jx.append(tool.jaccard(a[far], b[far]))
        self.assertLess(np.mean(js), 0.95)
        self.assertGreater(np.mean(jx), np.mean(js))

    def test_jaccard_edge_cases(self):
        z = np.zeros(5, bool)
        self.assertEqual(tool.jaccard(z, z), 1.0)
        self.assertEqual(tool.jaccard(np.array([1, 0], bool), np.array([0, 1], bool)), 0.0)


if __name__ == "__main__":
    unittest.main()
