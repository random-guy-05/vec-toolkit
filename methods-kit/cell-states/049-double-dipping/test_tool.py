import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

import math


class TestDoubleDipping(unittest.TestCase):
    def test_normal_pvalue_closed_form(self):
        X = np.r_[np.full(50, 0.0), np.full(50, 1.0)][:, None] + np.random.default_rng(0).normal(0, 1e-9, (100, 1))
        p = tool.welch_z_pvalues(X, np.r_[np.zeros(50, int), np.ones(50, int)])
        self.assertLess(p[0], 1e-12)
        a = np.random.default_rng(1).normal(size=(60, 1))
        lab = np.arange(60) % 2
        z = (a[lab == 0].mean() - a[lab == 1].mean()) / np.sqrt(a[lab == 0].var(ddof=1) / 30 + a[lab == 1].var(ddof=1) / 30)
        self.assertAlmostEqual(tool.welch_z_pvalues(a, lab)[0], math.erfc(abs(z) / 2 ** 0.5), places=12)

    def test_random_labels_are_calibrated(self):
        for seed in range(3):
            rate, _ = tool.false_positive_rates("random_labels", reps=15, seed=seed)
            self.assertAlmostEqual(rate, 0.05, delta=0.015)

    def test_clustering_then_testing_the_same_genes_is_wildly_anticonservative(self):
        for seed in range(3):
            rate, bonf = tool.false_positive_rates("cluster_then_test_same_genes", reps=10, seed=seed)
            self.assertGreater(rate, 0.2)
            self.assertGreater(bonf, 2)

    def test_independent_genes_stay_valid_but_correlated_genes_do_not(self):
        for seed in range(3):
            ind, _ = tool.false_positive_rates("cluster_on_independent_genes", reps=15, seed=seed)
            cor, _ = tool.false_positive_rates("cluster_on_correlated_genes", reps=15, seed=seed)
            self.assertAlmostEqual(ind, 0.05, delta=0.02)
            self.assertGreater(cor, 0.3)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        r = out["false_positive_rates"]
        self.assertGreater(r["cluster_then_test_same_genes"]["fraction_of_genes_p_below_0.05"], 0.2)


if __name__ == "__main__":
    unittest.main()
