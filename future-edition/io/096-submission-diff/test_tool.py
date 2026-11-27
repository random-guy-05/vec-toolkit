import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_096_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 23)


class TestDiff(unittest.TestCase):
    def test_recovers_injected_changes(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            X, g, c, C = T.make_v1(rng)
            X2, g2, c2, C2, truth = T.make_v2(rng, X, g, c, C)
            r = T.diff_submissions(X, g, c, X2, g2, c2, C, C2)
            self.assertEqual(sorted(t["gene"] for t in r["top_changed_genes"]), truth["modified_genes"])
            self.assertEqual(r["n_genes_changed"], 4)
            self.assertEqual(r["cells_removed"], truth["dropped"])
            self.assertEqual(len(r["cells_added"]), 5)
            self.assertTrue(np.allclose(r["coords"]["mean_translation"], [5, -3, 0]))
            self.assertLess(r["coords"]["rms_residual_after_translation"], 1e-9)
            self.assertAlmostEqual(r["coords"]["rms_radius_ratio"], 1.0)
            self.assertFalse(r["identical_content"])

    def test_reorder_only(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            X, g, c, C = T.make_v1(rng, 100, 10)
            p, q = rng.permutation(100), rng.permutation(10)
            r = T.diff_submissions(X, g, c, X[p][:, q], [g[j] for j in q], [c[i] for i in p], C, C[p])
            self.assertTrue(r["identical_content"]); self.assertTrue(r["only_reordered"])
            r = T.diff_submissions(X, g, c, X, g, c, C, C)
            self.assertTrue(r["identical_content"]); self.assertFalse(r["only_reordered"])

    def test_scale_change_detected(self):
        X, g, c, C = T.make_v1(np.random.default_rng(3), 200, 5)
        r = T.diff_submissions(X, g, c, X, g, c, C, C * 1.2 + 7)
        self.assertAlmostEqual(r["coords"]["rms_radius_ratio"], 1.2)
        self.assertGreater(r["coords"]["rms_residual_after_translation"], 1.0)

    def test_duplicate_names_rejected(self):
        with self.assertRaises(ValueError):
            T.diff_submissions(np.zeros((2, 2)), ["a", "a"], ["x", "y"], np.zeros((2, 2)), ["a", "b"], ["x", "y"])


if __name__ == "__main__":
    unittest.main()
