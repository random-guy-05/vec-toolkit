import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

SIZES = [1, 4, 16, 64, 200]


class TestSharedGenes(unittest.TestCase):
    def test_accuracy_rises_with_panel_size(self):
        curves = []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            XA, yA, XB, yB, _ = tool.make_platforms(rng)
            curves.append(tool.accuracy_curve(XA, yA, XB, yB, SIZES, rng, reps=8))
        c = np.mean(curves, 0)
        self.assertTrue(np.all(np.diff(c) > 0), c)
        self.assertLess(c[0], 0.4)
        self.assertGreater(c[-1], 0.9)

    def test_informed_panel_needs_fewer_genes(self):
        diffs = []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            XA, yA, XB, yB, _ = tool.make_platforms(rng)
            r = tool.accuracy_curve(XA, yA, XB, yB, [8], rng, reps=10)[0]
            i = tool.accuracy_curve(XA, yA, XB, yB, [8], rng, strategy="informed")[0]
            diffs.append(i - r)
        self.assertGreater(np.mean(diffs), 0.1)

    def test_per_platform_standardisation_removes_gain_and_offset(self):
        std, raw = [], []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            XA, yA, XB, yB, _ = tool.make_platforms(rng, gain_sd=0.8, offset_sd=3.0)
            g = rng.choice(200, 48, replace=False)
            std.append(tool.transfer_accuracy(XA, yA, XB, yB, g, True))
            raw.append(tool.transfer_accuracy(XA, yA, XB, yB, g, False))
        self.assertGreater(np.mean(std), np.mean(raw) + 0.2)

    def test_no_platform_effect_needs_no_standardisation(self):
        rng = np.random.default_rng(1)
        XA, yA, XB, yB, _ = tool.make_platforms(rng, gain_sd=0.0, offset_sd=0.0)
        g = np.arange(200)
        self.assertGreater(tool.transfer_accuracy(XA, yA, XB, yB, g, False), 0.9)

    def test_f_statistic_ranks_informative_genes_first(self):
        rng = np.random.default_rng(2)
        XA, yA, _, _, info = tool.make_platforms(rng, n=1500)
        F = tool.f_statistic(XA, yA)
        top = np.argsort(-F)[:int(info.sum())]
        self.assertGreater(info[top].mean(), 0.9)

    def test_saturation_fit_recovers_planted_curve(self):
        sizes = np.array([1, 2, 4, 8, 16, 32, 64, 128])
        acc = 0.95 - (0.95 - 0.2) * np.exp(-sizes / 20.0)
        f = tool.fit_saturation(sizes, acc, 0.2)
        self.assertAlmostEqual(f["plateau"], 0.95, delta=0.01)
        self.assertAlmostEqual(f["tau"], 20.0, delta=2.0)
        self.assertAlmostEqual(f["m95"], 20.0 * np.log(20), delta=6.0)


if __name__ == "__main__":
    unittest.main()
