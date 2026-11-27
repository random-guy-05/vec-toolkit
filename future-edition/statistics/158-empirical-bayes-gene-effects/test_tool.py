import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_158", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestEB(unittest.TestCase):
    def test_em_properties(self):
        rng = np.random.default_rng(0)
        beta, b, s = tool.simulate_effects(rng, m=800)
        r = tool.mixture_eb(b, s)
        self.assertAlmostEqual(r["weights"].sum(), 1.0)
        self.assertTrue(np.all(np.diff(r["loglik"]) >= -1e-8))
        self.assertTrue(np.all(np.abs(r["posterior_mean"]) <= np.abs(b) + 1e-12))
        self.assertTrue(np.all((r["lfsr"] >= 0) & (r["lfsr"] <= 1)))

    def test_shrinkage_beats_raw_and_corrects_selection(self):
        for seed in (1, 2, 3):
            rng = np.random.default_rng(seed)
            beta, b, s = tool.simulate_effects(rng)
            nb, _ = tool.normal_eb(b, s)
            pm = tool.mixture_eb(b, s)["posterior_mean"]
            raw = np.mean((b - beta) ** 2)
            self.assertLess(np.mean((nb - beta) ** 2), raw)
            self.assertLess(np.mean((pm - beta) ** 2), np.mean((nb - beta) ** 2))
            idx = np.argsort(-np.abs(b))[:50]
            infl_raw = np.abs(b[idx]).mean() / np.abs(beta[idx]).mean()
            infl_eb = np.abs(pm[idx]).mean() / np.abs(beta[idx]).mean()
            self.assertGreater(infl_raw, 1.05)
            self.assertLess(abs(infl_eb - 1), abs(infl_raw - 1))

    def test_all_null_shrinks_to_zero(self):
        rng = np.random.default_rng(4)
        s = np.full(1000, 0.2)
        b = rng.normal(0, s)
        nb, tau2 = tool.normal_eb(b, s)
        self.assertLess(tau2, 0.005)
        self.assertGreater(tool.mixture_eb(b, s)["weights"][:3].sum(), 0.9)  # sd <= 0.1 is indistinguishable from 0 at s = 0.2
        self.assertLess(np.abs(tool.mixture_eb(b, s)["posterior_mean"]).max(), 0.1)


if __name__ == "__main__":
    unittest.main()
