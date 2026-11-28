import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestDPT(unittest.TestCase):
    def test_spectral_matches_matrix_definition(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X, t = tool.horseshoe(150, rng)
            K = tool.adaptive_kernel(X, 8)
            a, b = tool.dpt_from_root(K, 3), tool.dpt_reference(K, 3)
            self.assertLess(np.max(np.abs(a - b)) / b.max(), 1e-6)

    def test_metric_properties(self):
        rng = np.random.default_rng(1)
        X, t = tool.horseshoe(120, rng)
        K = tool.adaptive_kernel(X, 8)
        self.assertEqual(tool.dpt_from_root(K, 5)[5], 0.0)
        self.assertAlmostEqual(tool.dpt_from_root(K, 5)[40], tool.dpt_from_root(K, 40)[5], places=8)
        w, psi = tool.diffusion_eigs(K)
        self.assertAlmostEqual(w[0], 1.0, places=9)
        self.assertTrue(np.all(w <= 1 + 1e-9))

    def test_orders_cells_along_curved_manifold(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X, t = tool.horseshoe(400, rng)
            K = tool.adaptive_kernel(X, 10)
            rho = tool.spearman(tool.dpt_from_root(K, 0), t)
            rho_eu = tool.spearman(np.linalg.norm(X - X[0], axis=1), t)
            self.assertGreater(rho, 0.97)
            self.assertGreater(rho, rho_eu + 0.05)

    def test_root_in_middle_gives_v_shape(self):
        rng = np.random.default_rng(3)
        X, t = tool.horseshoe(400, rng)
        K = tool.adaptive_kernel(X, 10)
        mid = int(np.argmin(np.abs(t - 0.5)))
        d = tool.dpt_from_root(K, mid)
        self.assertGreater(tool.spearman(d, np.abs(t - t[mid])), 0.9)

    def test_spearman_known(self):
        self.assertAlmostEqual(tool.spearman(np.arange(10), np.arange(10) ** 3), 1.0)
        self.assertAlmostEqual(tool.spearman(np.arange(10), -np.arange(10)), -1.0)

    def test_demo(self):
        out = tool.run_demo(2)
        self.assertGreater(out["spearman_with_true_arc_position"]["dpt_from_end_root"], 0.97)

if __name__ == "__main__":
    unittest.main()
