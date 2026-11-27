import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 4, 7)


class TestCompositionExtrap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {s: tool.run(s) for s in SEEDS}

    def test_noiseless_log_models_exact_raw_line_not(self):
        for s in SEEDS:
            nl = self.runs[s]["noiseless_max_l1"]
            self.assertLess(nl["multinomial_logit_ml"], 1e-9)
            self.assertLess(nl["logratio_linear_pseudo0.5"], 1e-6)
            self.assertGreater(nl["raw_linear_clipped"], 0.01)

    def test_raw_line_sums_to_one_but_goes_negative(self):
        for s in SEEDS:
            for sc in self.runs[s]["scenarios"]:
                for b in sc["by_target"]:
                    self.assertLess(b["raw_linear_sum_max_abs_dev_from_1"], 1e-12)
                self.assertGreater(sc["by_target"][-1]["raw_linear_share_reps_with_negative"], 0.5)

    def test_ml_score_equations(self):
        # at the ML fit, expected counts match observed counts in total and t-weighted, per type
        for s in SEEDS:
            w = ds.make_world(s, n_types=6, comp_slope_sd=0.6)
            st = np.arange(5.0)
            C = tool.counts_at(w, st, 300, np.random.default_rng(s))
            th = tool.multinomial_logit_fit(st, C, ridge=0.0)
            P = np.stack([ds.softmax(th[0] + th[1] * t) for t in st])
            E = C.sum(1, keepdims=True) * P
            np.testing.assert_allclose(E.sum(0), C.sum(0), atol=1e-6)
            np.testing.assert_allclose(st @ E, st @ C, atol=1e-6)

    def test_ml_invariant_to_reference_and_type_order(self):
        w = ds.make_world(3, n_types=6, comp_slope_sd=0.6)
        st = np.arange(5.0)
        C = tool.counts_at(w, st, 200, np.random.default_rng(0))
        p0 = tool.multinomial_logit(st, C, 8.0)
        np.testing.assert_allclose(tool.multinomial_logit(st, C, 8.0, ref=4), p0, atol=1e-6)
        perm = np.random.default_rng(1).permutation(6)
        np.testing.assert_allclose(tool.multinomial_logit(st, C[:, perm], 8.0), p0[perm], atol=1e-6)
        self.assertAlmostEqual(float(p0.sum()), 1.0, places=12)

    def test_log_models_beat_copy_last_with_enough_cells(self):
        for s in SEEDS:
            for b in self.runs[s]["scenarios"][0]["by_target"]:
                e = b["mean_l1"]
                self.assertLess(e["multinomial_logit_ml"], e["copy_last"])
                self.assertLess(e["logratio_linear_pseudo0.5"], e["copy_last"])

    def test_ml_beats_pseudocount_at_low_counts(self):
        wins, total, ml, lr = 0, 0, [], []
        for s in SEEDS:
            sc = self.runs[s]["scenarios"][1]
            self.assertGreater(sc["share_of_types_with_a_zero_count_stage"], 0.0)
            for b in sc["by_target"]:
                e = b["mean_l1"]
                wins += e["multinomial_logit_ml"] < e["logratio_linear_pseudo0.5"]
                total += 1
                ml.append(e["multinomial_logit_ml"]); lr.append(e["logratio_linear_pseudo0.5"])
            r = sc["by_target"][0]["rarest_type"]["mean_predicted"]
            # the pseudocount pulls the rarest type up
            self.assertGreater(r["logratio_linear_pseudo0.5"], r["multinomial_logit_ml"])
        # not in every world (a hard world at 40 cells can flip it), but in most and on average
        self.assertGreaterEqual(wins, 0.7 * total)
        self.assertLess(np.mean(ml), np.mean(lr))

    def test_deterministic(self):
        self.assertEqual(tool.run(7), self.runs[7])


if __name__ == "__main__":
    unittest.main()
