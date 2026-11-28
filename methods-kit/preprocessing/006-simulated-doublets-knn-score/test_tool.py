import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestDoubletScore(unittest.TestCase):
    def test_heterotypic_doublets_are_found(self):
        for seed in range(1, 6):
            X, is_d, het = tool.simulate(seed)
            sc = tool.doublet_scores(X, seed=seed)
            m = ~is_d | het
            self.assertGreater(tool.auc(sc[m], het[m]), 0.97)
            self.assertTrue(np.all((sc >= 0) & (sc <= 1)))
            top = np.argsort(-sc)[:int(is_d.sum())]
            called = np.zeros(len(sc), bool)
            called[top] = True
            self.assertGreater(called[het].mean(), 0.85)

    def test_homotypic_doublets_are_mostly_missed(self):
        rec_hom, rec_het = [], []
        for seed in range(1, 6):
            X, is_d, het = tool.simulate(seed)
            sc = tool.doublet_scores(X, seed=seed)
            called = np.zeros(len(sc), bool)
            called[np.argsort(-sc)[:int(is_d.sum())]] = True
            rec_hom.append(called[is_d & ~het].mean())
            rec_het.append(called[het].mean())
        self.assertLess(np.mean(rec_hom), 0.25)
        self.assertGreater(np.mean(rec_het) - np.mean(rec_hom), 0.6)

    def test_no_doublet_data_gives_flat_scores(self):
        X, is_d, het = tool.simulate(3, doublet_rate=0.0)
        self.assertFalse(is_d.any())
        sc = tool.doublet_scores(X, seed=3)
        self.assertLess(sc.max() - np.median(sc), 0.5)          # no clearly separated tail

    def test_heterotypic_scores_exceed_singlet_scores(self):
        # a heterotypic doublet lies between clusters
        X, is_d, het = tool.simulate(4)
        sc = tool.doublet_scores(X, seed=4)
        self.assertGreater(sc[het].mean(), sc[~is_d].mean() + 0.3)

    def test_deterministic_and_k_neighbours(self):
        X, *_ = tool.simulate(2, sizes=(60, 60), doublet_rate=0.1)
        a = tool.doublet_scores(X, k=7, seed=1)
        b = tool.doublet_scores(X, k=7, seed=1)
        self.assertTrue(np.array_equal(a, b))
        self.assertTrue(np.allclose(a * 7, np.round(a * 7)))      # fractions of exactly k neighbours


if __name__ == "__main__":
    unittest.main()
