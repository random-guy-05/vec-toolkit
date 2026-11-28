import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestMarkers(unittest.TestCase):
    def test_auroc_matches_pairwise_count_with_ties(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X = rng.poisson(1.5, (40, 6)).astype(float)       # many ties
            mask = rng.random(40) < 0.4
            a = tool.auroc(X, mask)
            for g in range(6):
                u = 0.0
                for x in X[mask, g]:
                    u += np.sum(x > X[~mask, g]) + 0.5 * np.sum(x == X[~mask, g])
                self.assertAlmostEqual(a[g], u / (mask.sum() * (~mask).sum()), places=12)

    def test_auroc_invariant_to_monotone_transform_but_fold_change_is_not(self):
        rng = np.random.default_rng(1)
        X = rng.gamma(2.0, 1.0, (60, 4)) + np.r_[np.ones(30), np.zeros(30)][:, None] * 0.7
        mask = np.arange(60) < 30
        np.testing.assert_allclose(tool.auroc(X, mask), tool.auroc(np.log1p(X), mask), atol=1e-12)
        self.assertFalse(np.allclose(tool.log2_fold_change(X, mask), tool.log2_fold_change(np.log1p(X), mask)))

    def test_group_swap_flips_signs(self):
        rng = np.random.default_rng(2)
        X = rng.gamma(2.0, 1.0, (50, 5))
        mask = rng.random(50) < 0.5
        np.testing.assert_allclose(tool.auroc(X, mask) + tool.auroc(X, ~mask), 1.0, atol=1e-12)
        np.testing.assert_allclose(tool.welch_t(X, mask), -tool.welch_t(X, ~mask), atol=1e-12)
        np.testing.assert_allclose(tool.log2_fold_change(X, mask), -tool.log2_fold_change(X, ~mask), atol=1e-12)

    def test_closed_forms(self):
        X = np.r_[np.full(10, 3.0), np.full(20, 1.0)][:, None]
        mask = np.arange(30) < 10
        self.assertAlmostEqual(tool.auroc(X, mask)[0], 1.0)
        self.assertAlmostEqual(tool.log2_fold_change(X, mask, pseudo=0.0)[0], np.log2(3.0))
        a, b = np.array([1., 2, 3, 4]), np.array([2., 4, 6, 8, 10, 12])
        X = np.r_[a, b][:, None]
        m = np.arange(10) < 4
        t = (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / 4 + b.var(ddof=1) / 6)
        self.assertAlmostEqual(tool.welch_t(X, m)[0], t, places=12)

    def test_null_labels_give_auroc_half(self):
        rng = np.random.default_rng(3)
        X = rng.poisson(2.0, (300, 200)).astype(float)
        mask = rng.random(300) < 0.3
        self.assertAlmostEqual(tool.auroc(X, mask).mean(), 0.5, delta=0.01)

    def test_each_score_listens_to_a_different_gene_class(self):
        for seed in range(4):
            C, N, lab, kinds = tool.simulate_counts(np.random.default_rng(seed))
            mask = lab == 0
            S = tool.all_scores(C, N, mask)
            R = {k: tool.ranks_desc(v) for k, v in S.items()}
            mean = lambda name, cls: R[name][kinds == cls].mean()
            for name in R:                                   # clean markers lead every list
                self.assertLess(mean(name, "clean"), 10)
            # rare bursts in a few target cells: fold change lifts them, AUROC does not
            self.assertLess(mean("log2FC", "burst"), 35)
            self.assertGreater(mean("AUROC", "burst"), 50)
            self.assertLess(mean("Welch_t", "burst"), mean("AUROC", "burst"))
            # a modest shift of a highly expressed gene: AUROC/t see it, detection cannot
            self.assertLess(mean("AUROC", "broad"), 20)
            self.assertGreater(mean("detection_specificity", "broad"), 250)
            self.assertGreater(mean("log2FC", "broad"), mean("AUROC", "broad"))
            # sparse markers (on in 40% of the group) rank higher by fold change than by AUROC
            self.assertLess(mean("log2FC", "sparse"), mean("AUROC", "sparse"))

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertEqual(set(out["mean_rank_by_gene_class"]),
                         {"AUROC", "Welch_t", "log2FC", "detection_specificity"})


if __name__ == "__main__":
    unittest.main()
