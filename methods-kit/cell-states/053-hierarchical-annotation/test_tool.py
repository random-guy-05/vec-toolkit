import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

def setup(seed):
    rng = np.random.default_rng(seed)
    mean = tool.node_means(rng, tool.PARENT)
    Xr, yr = tool.sample_cells(rng, mean, tool.KNOWN_LEAVES, 60)
    model = tool.fit_tree(Xr, yr, tool.PARENT)
    Xk, yk = tool.sample_cells(rng, mean, tool.KNOWN_LEAVES, 30)
    Xn, yn = tool.sample_cells(rng, mean, [tool.NOVEL_LEAF], 30)
    return model, np.vstack([Xk, Xn]), np.concatenate([yk, yn]), len(yk)


class TestHierarchy(unittest.TestCase):
    def test_tree_helpers(self):
        self.assertEqual(tool.ancestors("atrial_CM", tool.PARENT), ["atrial_CM", "cardiac", "mesoderm", "root"])
        self.assertEqual(tool.depth("root", tool.PARENT), 0)
        self.assertEqual(tool.depth("PSM", tool.PARENT), 3)

    def test_two_class_posterior_is_logistic(self):
        model = {"kids": {"root": ["a", "b"]}, "cent": {"a": np.array([0.0, 0.0]), "b": np.array([2.0, 0.0])}, "sd2": 1.5}
        x = np.array([0.7, 0.4])
        cs, p = tool.child_posterior(model, "root", x)
        # log-odds of a vs b = (|x-b|^2 - |x-a|^2) / (2 sd2) = (4 - 4 x1) / (2 sd2)
        lo = (4 - 4 * x[0]) / (2 * 1.5)
        self.assertAlmostEqual(p[0], 1 / (1 + np.exp(-lo)), places=12)
        self.assertAlmostEqual(p.sum(), 1.0)

    def test_threshold_extremes(self):
        model, X, y, nk = setup(0)
        leaves = set(tool.KNOWN_LEAVES)
        self.assertTrue(all(p in leaves for p in tool.annotate(model, X, 0.0)))
        self.assertTrue(all(p == "root" for p in tool.annotate(model, X, 1.01)))

    def test_raising_threshold_never_hurts_consistency_and_only_shortens_paths(self):
        for seed in range(5):
            model, X, y, nk = setup(seed)
            prev_c, prev_d = -1.0, 99.0
            for tau in (0.0, 0.5, 0.8, 0.95, 0.999):
                s = tool.score(tool.annotate(model, X, tau), y, tool.PARENT)
                self.assertGreaterEqual(s["consistent"], prev_c - 1e-12)
                self.assertLessEqual(s["mean_depth"], prev_d + 1e-12)
                prev_c, prev_d = s["consistent"], s["mean_depth"]

    def test_novel_leaf_goes_to_its_parent_instead_of_a_wrong_sibling(self):
        fr = []
        for seed in range(5):
            model, X, y, nk = setup(seed)
            flat = tool.flat_annotate(model, X)
            self.assertTrue(np.all(flat[nk:] != tool.NOVEL_LEAF))                # flat can never be right
            pred = tool.annotate(model, X, 0.999)
            fr.append(np.mean(pred[nk:] == "cardiac"))
            # the known cells keep their leaf label most of the time
            self.assertGreater(np.mean(pred[:nk] == y[:nk]), 0.7)
            self.assertGreater(tool.score(pred, y, tool.PARENT)["consistent"],
                               tool.score(flat, y, tool.PARENT)["consistent"])
        self.assertGreater(np.mean(fr), 0.25)                  # flat: always 0
        self.assertGreater(min(fr), 0.0)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertGreater(out["hierarchical_by_threshold"]["tau_0.99"]["consistent"], out["flat_leaf_classifier"]["consistent"])


if __name__ == "__main__":
    unittest.main()
