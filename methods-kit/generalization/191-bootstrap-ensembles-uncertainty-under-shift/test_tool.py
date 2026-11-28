import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _collect(feat, lam, seeds=12):
    acc = {}
    for r in range(seeds):
        rng = np.random.default_rng(r)
        x, y = tool.make_train(rng)
        ens = tool.bootstrap_ensemble(x, y, feat, 30, rng, lam)
        for reg, (xn, yn) in tool.regions(rng).items():
            acc.setdefault(reg, []).append(tool.uncertainty_summary(ens(xn), xn, yn))
    return {reg: {k: np.mean([s[k] for s in v]) for k in v[0]} for reg, v in acc.items()}


class TestEnsembles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.poly = _collect(tool.poly_features, 1e-6)
        cls.rbf = _collect(tool.rbf_features, 1e-2)

    def test_polynomial_spread_grows_when_extrapolating(self):
        s = {k: v["mean_spread"] for k, v in self.poly.items()}
        self.assertGreater(s["just_outside"], 3 * s["inside_range"])
        self.assertGreater(s["far_outside"], 5 * s["just_outside"])

    def test_error_grows_with_distance_for_both_families(self):
        for res in (self.poly, self.rbf):
            self.assertGreater(res["far_outside"]["mean_abs_error"], 3 * res["inside_range"]["mean_abs_error"])

    def test_rbf_ensemble_is_overconfident_far_away(self):
        far = self.rbf["far_outside"]
        self.assertLess(far["coverage_1.96_spread"], 0.4)
        self.assertLess(far["mean_spread"], 0.5 * far["mean_abs_error"])
        # the polynomial ensemble's spread is the same size as its error, the RBF one is not
        pf = self.poly["far_outside"]
        self.assertGreater(pf["mean_spread"], 0.8 * pf["mean_abs_error"])

    def test_spread_alone_misses_noise_inside_the_range(self):
        for res in (self.poly, self.rbf):
            ins = res["inside_range"]
            self.assertLess(ins["coverage_1.96_spread"], 0.6)
            self.assertAlmostEqual(ins["coverage_spread_plus_noise"], 0.95, delta=0.03)

    def test_coverage_under_shift_depends_on_the_family(self):
        k = "coverage_spread_plus_noise"
        self.assertGreater(self.rbf["inside_range"][k], 0.9)
        self.assertLess(self.rbf["far_outside"][k], 0.5)             # collapses under shift
        self.assertGreater(self.poly["far_outside"][k], 0.9)         # wide, so it keeps covering

    def test_spread_and_error_correlate_across_regions_for_polynomial(self):
        e = [v["mean_abs_error"] for v in self.poly.values()]
        s = [v["mean_spread"] for v in self.poly.values()]
        self.assertGreater(np.corrcoef(np.log(e), np.log(s))[0, 1], 0.8)

    def test_ensemble_shape_and_determinism(self):
        rng = np.random.default_rng(0)
        x, y = tool.make_train(rng)
        a = tool.bootstrap_ensemble(x, y, tool.poly_features, 7, np.random.default_rng(1))(np.linspace(-1, 1, 11))
        b = tool.bootstrap_ensemble(x, y, tool.poly_features, 7, np.random.default_rng(1))(np.linspace(-1, 1, 11))
        self.assertEqual(a.shape, (7, 11))
        self.assertTrue(np.array_equal(a, b))


if __name__ == "__main__":
    unittest.main()
