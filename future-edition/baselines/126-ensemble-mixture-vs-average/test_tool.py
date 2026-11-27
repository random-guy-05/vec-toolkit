import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 5, 7)


class TestEnsembleMixtureVsAverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {s: tool.run(s) for s in SEEDS}

    def test_identity_is_exact_and_matches_closed_form(self):
        for s in SEEDS:
            e = self.runs[s]["truth_is_A_or_B"]
            self.assertLess(e["identity_constant_spread"], 1e-10)
            self.assertAlmostEqual(e["identity_constant"], e["identity_constant_closed_form_ED_AB_over_4"], places=5)
            for v in e["methods"].values():
                self.assertAlmostEqual(v["expected_energy"] - v["excess_over_floor"], e["identity_constant"], places=3)

    def test_identity_for_arbitrary_point_sets(self):
        rng = np.random.default_rng(0)
        TA, TB = rng.normal(size=(40, 3)), rng.normal(size=(40, 3)) + 2
        vals = [tool.expected_energy_identity(rng.normal(size=(int(n), 3)) * sc, TA, TB)
                for n, sc in ((10, 1), (55, 3), (40, 0.1))]
        self.assertLess(np.ptp(vals), 1e-12)
        self.assertAlmostEqual(vals[0], tool.energy_full(TA, TB) / 4, places=12)

    def test_within_trace_closed_forms(self):
        for s in SEEDS:
            for b in self.runs[s]["truth_between_A_and_B"]:
                m, cf = b["methods"], b["closed_form_within_trace"]
                self.assertAlmostEqual(m["paired_average"]["within_trace"], cf["paired_average"], places=2)
                self.assertLess(abs(m["mixture"]["within_trace"] / cf["mixture"] - 1), 0.05)
                self.assertLess(abs(m["independent_average"]["within_trace"] / cf["independent_average"] - 1), 0.05)
                self.assertGreater(m["mixture"]["within_trace"], cf["truth"])
                self.assertLess(m["independent_average"]["within_trace"], cf["truth"])

    def test_truth_between_paired_average_wins(self):
        for s in SEEDS:
            for b in self.runs[s]["truth_between_A_and_B"]:
                self.assertEqual(b["best"], "paired_average")
                m = b["methods"]
                self.assertLess(m["paired_average"]["energy"], 1.5 * m["oracle_resample"]["energy"])
                self.assertLess(m["paired_average"]["type_mean_rmse"], 1e-9)
                self.assertLess(m["independent_average"]["type_mean_rmse"], 1e-9)

    def test_truth_either_mixture_wins_on_energy_not_on_means(self):
        for s in SEEDS:
            e = self.runs[s]["truth_is_A_or_B"]
            m = e["methods"]
            self.assertEqual(e["best_expected_energy"], "mixture")
            self.assertLess(m["mixture"]["excess_over_floor"], 0.6 * m["paired_average"]["excess_over_floor"])
            self.assertLess(m["paired_average"]["expected_energy"], m["independent_average"]["expected_energy"])
            # the mean-based error is the same for every 50/50 combination (up to the mixture's sampling)
            ref = m["paired_average"]["expected_sq_type_mean_err"]
            self.assertAlmostEqual(m["independent_average"]["expected_sq_type_mean_err"], ref, places=6)
            self.assertLess(abs(m["mixture"]["expected_sq_type_mean_err"] - ref), 0.05 * ref)
            self.assertGreater(m["A_only"]["expected_sq_type_mean_err"], 1.8 * ref)

    def test_deterministic(self):
        self.assertEqual(tool.run(7), self.runs[7])


if __name__ == "__main__":
    unittest.main()
