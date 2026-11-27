import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)


class TestStageJitter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = {s: tool.run(s) for s in SEEDS}

    def test_erfinv(self):
        for y in (-0.99, -0.5, 0.0, 0.3, 0.9, 0.999):
            self.assertAlmostEqual(math.erf(float(tool._erfinv(np.array([y]))[0])), y, places=10)

    def test_closed_form_variance(self):
        for s in SEEDS:
            r = self.R[s]
            k = r["main_type"]
            w = ds.make_world(s, comp_slope_sd=0.1)
            for key, v in r["results"].items():
                spread = float(key.split("=")[1])
                m = v["main_type_mean_gene_variance"]
                self.assertAlmostEqual(m["closed_form_integrated"] - m["closed_form_point"],
                                       spread ** 2 * float((w.b[k] ** 2).mean()), delta=2e-4)
                self.assertAlmostEqual(m["integrated_30k_cells"], m["closed_form_integrated"],
                                       delta=0.025 * m["closed_form_integrated"])

    def test_point_prediction_too_narrow(self):
        for s in SEEDS:
            m = self.R[s]["results"]["s=1.0"]["main_type_mean_gene_variance"]
            self.assertLess(m["point"], m["truth_pooled"] - 0.02)
            self.assertAlmostEqual(m["integrated"], m["truth_pooled"], delta=0.06 * m["truth_pooled"])

    def test_energy_detects_spread_only_when_large(self):
        gaps1, gaps0 = [], []
        for s in SEEDS:
            res = self.R[s]["results"]
            g1 = res["s=1.0"]["energy_gap_point_minus_integrated"]["mean"]
            self.assertGreater(g1, 0)
            gaps1.append(g1)
            gaps0.append(res["s=0.0"]["energy_gap_point_minus_integrated"]["mean"])
        self.assertGreater(np.mean(gaps1), 3 * abs(np.mean(gaps0)))

    def test_means_do_not_distinguish(self):
        for s in SEEDS:
            for v in self.R[s]["results"].values():
                pb = v["mean_pseudobulk_rmse_to_pooled_truth"]
                self.assertLess(abs(pb["point"] - pb["integrated"]), 0.015)

    def test_zero_spread_integration_is_point_stage(self):
        seen = []
        tool.integrated_prediction(lambda t, m, r: (seen.append(t) or (np.zeros(m, int), np.zeros((m, 2)))),
                                   3.0, 0.0, 100, np.random.default_rng(0))
        self.assertTrue(all(t == 3.0 for t in seen))

    def test_deterministic(self):
        self.assertEqual(tool.run(7), self.R[7])


if __name__ == "__main__":
    unittest.main()
