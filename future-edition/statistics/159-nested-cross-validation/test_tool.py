import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_159", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestNestedCV(unittest.TestCase):
    def test_kfold_partition(self):
        folds = tool.kfold_indices(23, 5, np.random.default_rng(0))
        te = np.concatenate([t for _, t in folds])
        self.assertEqual(sorted(te.tolist()), list(range(23)))
        for tr, t in folds:
            self.assertEqual(len(set(tr) & set(t)), 0)

    def test_ridge_closed_form(self):
        rng = np.random.default_rng(1)
        X = rng.normal(size=(50, 3))
        y = 2 + X @ np.array([1.0, -1, 0.5])
        b0, b = tool.ridge_fit(X, y, 1e-10)
        self.assertAlmostEqual(b0, 2.0, places=6)
        self.assertTrue(np.allclose(b, [1, -1, 0.5], atol=1e-6))

    def test_selected_cv_optimistic_nested_less_biased(self):
        sel, nes, tru = [], [], []
        for seed in (2, 3, 4):
            rng = np.random.default_rng(seed)
            for _ in range(5):
                r = tool.one_replicate(rng)
                sel.append(r["selected_cv"]); nes.append(r["nested_cv"]); tru.append(r["true_test"])
        sel, nes, tru = map(np.array, (sel, nes, tru))
        self.assertGreater((tru - sel).mean(), 0.05)
        self.assertLess(abs((nes - tru).mean()), abs((sel - tru).mean()))


if __name__ == "__main__":
    unittest.main()
