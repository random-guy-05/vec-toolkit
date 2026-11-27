import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_151", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestPairedBootstrap(unittest.TestCase):
    def test_paired_narrower_and_covers(self):
        for seed in (1, 2):
            rng = np.random.default_rng(seed)
            s, _, _ = tool.coverage_study(rng, reps=80, n_boot=300)
            self.assertLess(s["paired"]["mean_width"], 0.6 * s["independent"]["mean_width"])
            self.assertGreater(s["paired"]["coverage_95"], 0.85)
            self.assertGreater(s["paired"]["fraction_excluding_zero"], s["independent"]["fraction_excluding_zero"])

    def test_no_gain_when_losses_independent(self):
        for seed in (3, 4):
            rng = np.random.default_rng(seed)
            la, lb = rng.normal(1, 1, 400), rng.normal(1, 1, 400)
            _, (p0, p1) = tool.paired_bootstrap_ci(la, lb, rng, 2000)
            _, (i0, i1) = tool.independent_bootstrap_ci(la, lb, rng, 2000)
            self.assertTrue(0.8 < (i1 - i0) / (p1 - p0) < 1.25)

    def test_generic_equals_decomposable(self):
        rng = np.random.default_rng(5)
        la, lb = rng.random(50), rng.random(50) + 0.1
        o1, ci1 = tool.paired_bootstrap_metric(lambda ix: la[ix].mean(), lambda ix: lb[ix].mean(), 50,
                                               np.random.default_rng(9), n_boot=200)
        g = np.random.default_rng(9)
        idx = np.array([g.integers(0, 50, 50) for _ in range(200)])
        d = lb[idx].mean(1) - la[idx].mean(1)
        self.assertAlmostEqual(o1, lb.mean() - la.mean())
        self.assertAlmostEqual(ci1[0], float(np.quantile(d, 0.025)))

    def test_kde_nll_closed_form(self):
        # single reference point: NLL of a Gaussian with sd = bw
        p = np.array([[0.0, 0.0], [1.0, 0.0]])
        v = tool.kde_nll(p, np.array([[0.0, 0.0]]), bw=1.0)
        self.assertTrue(np.allclose(v, [np.log(2 * np.pi), np.log(2 * np.pi) + 0.5]))


if __name__ == "__main__":
    unittest.main()
