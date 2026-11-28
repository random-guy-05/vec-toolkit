import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _setup(seed):
    rng = np.random.default_rng(seed)
    (Xtr, ytr), (Xte, yte) = tool.make_cells(rng, n=800)
    return Xtr, ytr, Xte, yte


class TestShiftSweeps(unittest.TestCase):
    def test_severity_zero_is_identity(self):
        X, y = np.random.default_rng(0).normal(size=(50, 6)), np.arange(50) % 3
        for kind in tool.SHIFT_KINDS:
            Xs, ys = tool.apply_shift(X, y, kind, 0.0, np.random.default_rng(1))
            self.assertTrue(np.array_equal(Xs, X), kind)
            self.assertTrue(np.array_equal(ys, y), kind)

    def test_shift_magnitudes(self):
        rng = np.random.default_rng(2)
        X, y = rng.normal(size=(4000, 20)), rng.integers(0, 4, 4000)
        Xo, _ = tool.apply_shift(X, y, "offset", 1.5, np.random.default_rng(3))
        self.assertAlmostEqual(np.sqrt(np.mean((Xo - X).mean(0) ** 2)), 1.5, places=9)   # RMS offset per gene
        Xd, _ = tool.apply_shift(X, y, "dropout", 0.3, np.random.default_rng(3))
        self.assertAlmostEqual(np.mean(Xd == 0), 0.3, delta=0.01)
        _, yc = tool.apply_shift(X, y, "composition", 0.5, np.random.default_rng(3))
        share = 0.5 * np.mean(y == 0) + 0.5
        self.assertAlmostEqual(np.mean(yc == 0), share, delta=0.005)
        _, y1 = tool.apply_shift(X, y, "composition", 1.0, np.random.default_rng(3))
        self.assertTrue(np.all(y1 == 0))

    def test_raw_model_degrades_monotonically_under_offset_and_noise(self):
        for kind in ("offset", "noise", "dropout", "gene_gain"):
            curves = []
            for seed in range(4):
                Xtr, ytr, Xte, yte = _setup(seed)
                curves.append(tool.shift_sweep(tool.nearest_centroid(Xtr, ytr), Xte, yte, kind, tool.GRIDS[kind], reps=3, seed=seed)["mean"])
            c = np.mean(curves, 0)
            self.assertTrue(np.all(np.diff(c) < 0), (kind, c))
            self.assertLess(c[-1], c[0] - 0.1, kind)

    def test_standardised_model_is_exactly_invariant_to_offset_and_gain(self):
        for seed in range(4):
            Xtr, ytr, Xte, yte = _setup(seed)
            pred = tool.nearest_centroid(Xtr, ytr, standardise=True)
            base = pred(Xte)
            for kind in ("offset", "gene_gain"):
                Xs, _ = tool.apply_shift(Xte, yte, kind, 1.0, np.random.default_rng(seed))
                self.assertTrue(np.array_equal(pred(Xs), base), kind)

    def test_sweep_exposes_the_composition_assumption(self):
        # per-batch z-scoring assumes the same cell-type mix: a composition sweep breaks it,
        # while the raw model (which reads each cell on its own) is unaffected
        raw, std = [], []
        for seed in range(4):
            Xtr, ytr, Xte, yte = _setup(seed)
            g = tool.GRIDS["composition"]
            raw.append(tool.shift_sweep(tool.nearest_centroid(Xtr, ytr), Xte, yte, "composition", g, reps=2, seed=seed)["mean"])
            std.append(tool.shift_sweep(tool.nearest_centroid(Xtr, ytr, True), Xte, yte, "composition", g, reps=2, seed=seed)["mean"])
        raw, std = np.mean(raw, 0), np.mean(std, 0)
        self.assertGreater(raw[-1], raw[0] - 0.03)
        self.assertLess(std[-1], std[0] - 0.4)

    def test_breakpoint_and_area_closed_form(self):
        s = np.linspace(0, 1, 11)
        m = 0.9 - 0.1 * s
        self.assertAlmostEqual(tool.breakpoint(s, m, 0.05), 0.5, places=9)
        self.assertAlmostEqual(tool.breakpoint(s, m, 0.035), 0.35, places=9)        # between grid points
        self.assertEqual(tool.breakpoint(s, m, 0.2), float("inf"))
        self.assertAlmostEqual(tool.degradation_area(s, m), 0.05, places=9)        # mean of 0.1 * s
        self.assertEqual(tool.degradation_area(s, np.full(11, 0.8)), 0.0)

    def test_common_random_numbers_and_determinism(self):
        Xtr, ytr, Xte, yte = _setup(5)
        pred = tool.nearest_centroid(Xtr, ytr)
        a = tool.shift_sweep(pred, Xte, yte, "noise", [0, 0.5, 1.0], reps=3, seed=9)
        b = tool.shift_sweep(pred, Xte, yte, "noise", [0, 0.5, 1.0], reps=3, seed=9)
        self.assertTrue(np.array_equal(a["mean"], b["mean"]))
        # with the same draw at every severity, the clean point has zero spread across reps
        self.assertEqual(a["sd"][0], 0.0)


if __name__ == "__main__":
    unittest.main()
