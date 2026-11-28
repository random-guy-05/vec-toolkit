import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_121_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestGuideMixture(unittest.TestCase):
    def test_parameters_recovered(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            y = np.where(rng.random(5000) < 0.2, rng.poisson(30, 5000), rng.poisson(1.5, 5000))
            f = tool.fit_poisson_mixture(y)
            self.assertAlmostEqual(f["lam_bg"], 1.5, delta=0.15)
            self.assertAlmostEqual(f["lam_sig"], 30, delta=1.5)
            self.assertAlmostEqual(f["pi"], 0.2, delta=0.02)

    def test_loglik_monotone(self):
        rng = np.random.default_rng(1)
        y = np.where(rng.random(2000) < 0.3, rng.poisson(12, 2000), rng.poisson(2, 2000))
        t = np.array(tool.fit_poisson_mixture(y)["loglik"])
        self.assertGreater(len(t), 3)
        self.assertTrue(np.all(np.diff(t) > -1e-6))

    def test_mixture_beats_fixed_cutoff(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            C, truth, depth, _, _ = tool.simulate(rng, n=3000)
            _, call, _ = tool.assign_guides(C, depth)
            p, r = tool.precision_recall(call, truth)
            p1, r1 = tool.precision_recall(C >= 1, truth)
            self.assertGreater(p, 0.97)
            self.assertGreater(r, 0.97)
            self.assertLess(p1, 0.5)          # ambient counts make ">= 1 UMI" a poor rule here

    def test_rescaling_exposure_leaves_posterior_unchanged(self):
        rng = np.random.default_rng(3)
        y = np.where(rng.random(1500) < 0.25, rng.poisson(20, 1500), rng.poisson(2, 1500))
        s = np.exp(rng.normal(0, 0.3, 1500))
        a = tool.fit_poisson_mixture(y, s)
        b = tool.fit_poisson_mixture(y, 5.0 * s)
        self.assertTrue(np.allclose(a["post"], b["post"], atol=1e-6))
        self.assertAlmostEqual(a["lam_sig"], 5.0 * b["lam_sig"], delta=1e-4 * a["lam_sig"])

    def test_depth_correction_helps(self):
        rng = np.random.default_rng(5)
        C, truth, depth, _, _ = tool.simulate(rng, n=4000, ambient=3.0, sig=(8, 14))
        f1 = np.mean([tool.precision_recall(tool.assign_guides(C, depth)[1], truth)[i] for i in (0, 1)])
        f0 = np.mean([tool.precision_recall(tool.assign_guides(C)[1], truth)[i] for i in (0, 1)])
        self.assertGreaterEqual(f1, f0 - 0.005)

    def test_demo_runs(self):
        out = tool.run_demo(2)
        self.assertGreater(out["mixture"]["precision"], 0.95)


if __name__ == "__main__":
    unittest.main()
