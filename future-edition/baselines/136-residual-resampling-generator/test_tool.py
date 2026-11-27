import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 4, 7)


class TestResidualResampling(unittest.TestCase):
    def test_residuals_preserve_covariance_and_means_exactly(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            w = ds.make_world(s)
            tl, tX = ds.sample_cells(w, 2.0, 400, rng)
            pm = ds.type_means(w, 3.0)
            labels_out = rng.permutation(tl)  # same per-type counts as training
            X = tool.residual_resample(pm, tl, tX, labels_out, rng, replace=False)
            for k in range(w.K):
                m, mt = labels_out == k, tl == k
                if mt.sum() < 3:
                    continue
                np.testing.assert_allclose(X[m].mean(0), pm[k], atol=1e-10)
                np.testing.assert_allclose(np.cov(X[m], rowvar=False), np.cov(tX[mt], rowvar=False), atol=1e-10)

    def test_at_mean_has_exact_means_and_no_spread(self):
        w = ds.make_world(3)
        pm = ds.type_means(w, 1.0)
        L = np.array([0, 1, 1, 2, 3, 3])
        X = tool.at_mean(pm, L)
        np.testing.assert_array_equal(X, pm[L])

    def test_independent_gaussian_drops_gene_correlation(self):
        for s in SEEDS:
            g = tool.run(s)
            truth = g["truth_mean_abs_offdiag_corr_main_type"]
            ind = g["generators"]["independent_gaussian"]["mean_abs_offdiag_corr_main_type"]
            res = g["generators"]["residual_resample"]["mean_abs_offdiag_corr_main_type"]
            self.assertLess(ind, 0.08)
            self.assertGreater(truth, 0.15)
            self.assertAlmostEqual(res, truth, delta=0.06)

    def test_covariance_error_ordering(self):
        for s in SEEDS:
            g = tool.run(s)["generators"]
            self.assertEqual(g["at_mean"]["cov_rel_frobenius"], 1.0)
            self.assertLess(g["residual_resample"]["cov_rel_frobenius"], g["independent_gaussian"]["cov_rel_frobenius"])

    def test_energy_ranking(self):
        e = {k: [] for k in ("at_mean", "independent_gaussian", "residual_resample")}
        for s in SEEDS:
            g = tool.run(s)["generators"]
            for k in e:
                e[k].append(g[k]["energy"])
            self.assertEqual(tool.run(s)["energy_ranking_best_first"][-1], "at_mean")
            self.assertLess(g["residual_resample"]["energy"], g["independent_gaussian"]["energy"], s)
        self.assertLess(np.mean(e["residual_resample"]), np.mean(e["independent_gaussian"]))

    def test_deterministic(self):
        self.assertEqual(tool.run(5), tool.run(5))


if __name__ == "__main__":
    unittest.main()
