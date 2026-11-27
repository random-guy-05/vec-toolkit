import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)


class TestInterpStencils(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {s: tool.run(s) for s in SEEDS}

    def test_lagrange_weights_reproduce_polynomials(self):
        rng = np.random.default_rng(0)
        for deg in (1, 2, 3):
            nodes = np.sort(rng.uniform(0, 5, deg + 1))
            t = float(rng.uniform(0, 5))
            l = tool.lagrange_weights(nodes, t)
            for p in range(deg + 1):
                self.assertAlmostEqual(float(l @ nodes ** p), t ** p, places=9)

    def test_stencil_weights(self):
        W = tool.stencils(1.5, [0, 1, 2, 3])
        np.testing.assert_allclose(W["linear"], [0, .5, .5, 0])
        np.testing.assert_allclose(W["cubic"], [-1 / 16, 9 / 16, 9 / 16, -1 / 16])
        for v in W.values():
            self.assertAlmostEqual(float(v.sum()), 1.0, places=12)
        # quadratic and cubic are exact for t^2, so their curvature bias is zero
        st = np.array([0, 1, 2, 3.0])
        self.assertAlmostEqual(float(W["quadratic"] @ st ** 2), 1.5 ** 2, places=12)
        self.assertAlmostEqual(float(W["cubic"] @ st ** 2), 1.5 ** 2, places=12)

    def test_linear_bias_closed_form(self):
        for c in (-0.3, 0.1, 0.7):
            f = lambda t: 2.0 + 0.4 * t + c * t * t
            for t0, t1, t in ((0, 2, 1.2), (1, 3, 2.5)):
                chord = f(t0) + (f(t1) - f(t0)) * (t - t0) / (t1 - t0)
                self.assertAlmostEqual(chord - f(t), tool.linear_bias_closed_form(c, t0, t1, t), places=12)

    def test_noiseless_errors(self):
        for s in SEEDS:
            r = self.runs[s]
            for sc in r["scenarios"]:
                ne = sc["noiseless_max_abs_error"]
                self.assertLess(ne["quadratic"], 1e-9)          # the simulator is quadratic in t
                self.assertLess(ne["cubic"], 1e-9)
                c_max = np.abs(ds.make_world(s, curvature=sc["curvature_sd"]).c).max()
                self.assertAlmostEqual(ne["linear"], round(c_max * 0.25, 6), places=5)

    def test_closed_form_mse_tracks_empirical(self):
        for s in SEEDS:
            for sc in self.runs[s]["scenarios"]:
                for k, v in sc["closed_form_mse"].items():
                    self.assertLess(abs(sc["empirical_mse"][k] / v - 1), 0.3)

    def test_noise_amplification(self):
        r = self.runs[7]
        amp = r["noise_amplification_sum_l2"]
        self.assertLess(amp["linear"], amp["cubic"])
        self.assertLess(amp["linear"], amp["quadratic"])

    def test_regime_choice(self):
        for s in SEEDS:
            sc = {(x["curvature_sd"], x["cells_per_stage"]): x for x in self.runs[s]["scenarios"]}
            self.assertEqual(sc[(0.0, 80)]["best_fixed"], "linear")
            self.assertEqual(sc[(0.0, 1500)]["best_fixed"], "linear")
            self.assertNotEqual(sc[(0.15, 1500)]["best_fixed"], "linear")
            for x in sc.values():
                e = x["empirical_mse"]
                best = min(e[k] for k in ("linear", "quadratic", "cubic"))
                self.assertLess(e["per_gene_choice"], 1.25 * best)

    def test_deterministic(self):
        self.assertEqual(tool.run(7), self.runs[7])


if __name__ == "__main__":
    unittest.main()
