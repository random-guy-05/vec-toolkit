import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_082_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 13)


class TestAlign(unittest.TestCase):
    def test_permutation_recovered_exactly(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            panel = T.gene_names(rng, 40)
            X = rng.random((30, 40))
            perm = rng.permutation(40)
            A, cols, rep = T.align_to_panel(X[:, perm], [panel[i] for i in perm], panel)
            self.assertTrue(np.array_equal(A, X))
            self.assertEqual(cols, panel)
            self.assertEqual(rep["order_was_identity"], bool(np.array_equal(perm, np.arange(40))))

    def test_missing_raises_drop_and_fill_are_explicit(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            panel = T.gene_names(rng, 20)
            X = rng.random((10, 20))
            keep = sorted(rng.choice(20, 15, replace=False))
            Xs, gs = X[:, keep], [panel[i] for i in keep]
            with self.assertRaises(T.PanelError) as cm:
                T.align_to_panel(Xs, gs, panel)
            self.assertEqual(len(cm.exception.report["missing"]), 5)
            D, cols, _ = T.align_to_panel(Xs, gs, panel, on_missing="drop")
            self.assertEqual(cols, gs); self.assertTrue(np.array_equal(D, Xs))
            with self.assertRaises(ValueError):
                T.align_to_panel(Xs, gs, panel, on_missing="fill")
            F, cols, rep = T.align_to_panel(Xs, gs, panel, on_missing="fill", fill_value=-1.0)
            self.assertEqual(len(rep["filled"]), 5)
            self.assertTrue(np.all(F[:, [panel.index(m) for m in rep["filled"]]] == -1.0))
            self.assertTrue(np.array_equal(F[:, keep], Xs))

    def test_duplicates_rejected(self):
        with self.assertRaises(T.PanelError):
            T.align_to_panel(np.zeros((2, 3)), ["A", "B", "A"], ["A", "B"])

    def test_near_miss_found(self):
        r = T.run(3)
        self.assertEqual(len(r["case_damaged"]["missing"]), 3)
        self.assertEqual(len(r["case_damaged"]["near_miss"]), 3)

    def test_positional_misalignment_destroys_signal(self):
        for s in SEEDS:
            r = T.run(s)
            self.assertGreater(r["name_aligned_mean_gene_corr"], 0.8)
            self.assertLess(abs(r["positional_mean_gene_corr"]), 0.3)
            self.assertTrue(r["aligned_equals_truth_order"])


if __name__ == "__main__":
    unittest.main()
