import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestSNN(unittest.TestCase):
    def test_matches_set_reference(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X = rng.standard_normal((90, 4))
            idx = tool.knn_indices(X, 8)
            for inc in (True, False):
                a = tool.snn_weights(idx, inc)
                b = tool.snn_weights_reference(idx, inc)
                self.assertTrue(np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]))
                self.assertTrue(np.allclose(a[2], b[2], atol=1e-12))

    def test_clique_closed_form(self):
        k = 9
        n = k + 1
        idx = np.array([[j for j in range(n) if j != i] for i in range(n)])
        w_self = tool.snn_weights(idx, include_self=True)[2]
        w_noself = tool.snn_weights(idx, include_self=False)[2]
        self.assertTrue(np.allclose(w_self, 1.0))                       # N_i + i is the whole clique
        self.assertTrue(np.allclose(w_noself, (k - 1) / (k + 1)))       # |inter| = k-1, |union| = k+1

    def test_bounds_and_symmetry_of_edge_list(self):
        rng = np.random.default_rng(1)
        idx = tool.knn_indices(rng.standard_normal((100, 5)), 10)
        r, c, w = tool.snn_weights(idx)
        self.assertTrue(np.all(r < c))
        self.assertTrue(np.all((w > 0) & (w <= 1)))                      # kNN edge partners always share themselves
        self.assertEqual(len(set(zip(r.tolist(), c.tolist()))), len(r))

    def test_invariant_to_similarity_transform(self):
        rng = np.random.default_rng(2)
        X = rng.standard_normal((120, 3))
        Q, _ = np.linalg.qr(rng.standard_normal((3, 3)))
        a = tool.snn_weights(tool.knn_indices(X, 10))
        b = tool.snn_weights(tool.knn_indices(5.0 * X @ Q + 3.0, 10))
        self.assertTrue(np.array_equal(a[0], b[0]) and np.allclose(a[2], b[2]))

    def test_density_adaptive_while_length_is_not(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X, lab = tool.make_two_densities(rng)
            idx = tool.knn_indices(X, 15)
            r, c, w = tool.snn_weights(idx)
            length = np.linalg.norm(X[r] - X[c], axis=1)
            w0 = w[(lab[r] == 0) & (lab[c] == 0)].mean()
            w1 = w[(lab[r] == 1) & (lab[c] == 1)].mean()
            l0 = length[(lab[r] == 0) & (lab[c] == 0)].mean()
            l1 = length[(lab[r] == 1) & (lab[c] == 1)].mean()
            self.assertAlmostEqual(w0, w1, delta=0.04)
            self.assertGreater(l1 / l0, 3.0)
            cross = lab[r] != lab[c]
            self.assertLess(w[cross].mean(), min(w0, w1))
            ret = tool.edge_retention(r, c, w, lab, cross, lambda s, t: s >= t, 0.7)
            self.assertLess(abs(ret["population_0"] - ret["population_1"]), 0.1)
            retl = tool.edge_retention(r, c, length, lab, cross, lambda s, t: s <= t, 0.3)
            self.assertGreater(retl["population_0"] - retl["population_1"], 0.15)

    def test_auc_helper(self):
        s = np.array([0.1, 0.2, 0.8, 0.9])
        self.assertEqual(tool.auc_low_is_positive(s, np.array([1, 1, 0, 0], bool)), 1.0)
        self.assertEqual(tool.auc_low_is_positive(s, np.array([0, 0, 1, 1], bool)), 0.0)

    def test_demo(self):
        self.assertLess(tool.run_demo(3)["max_abs_difference_vs_set_reference"], 1e-12)


if __name__ == "__main__":
    unittest.main()
