import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestDiffusionMap(unittest.TestCase):
    def test_markov_matrix_and_spectrum(self):
        rng = np.random.default_rng(0)
        X = rng.standard_normal((80, 3))
        for alpha in (0.0, 0.5, 1.0):
            P = tool.transition_matrix(X, 1.0, alpha)
            self.assertTrue(np.allclose(P.sum(1), 1.0))
            coords, w = tool.diffusion_map(X, 1.0, alpha, 4)
            self.assertAlmostEqual(w[0], 1.0, places=10)
            self.assertTrue(np.all(w[1:] < 1.0) and np.all(np.diff(w) <= 1e-12))
            ev = np.sort(np.linalg.eigvals(P).real)[::-1][:5]
            self.assertTrue(np.allclose(ev, w, atol=1e-8))

    def test_right_eigenvectors_of_P(self):
        rng = np.random.default_rng(1)
        X = rng.standard_normal((60, 2))
        P = tool.transition_matrix(X, 0.8, 1.0)
        coords, w = tool.diffusion_map(X, 0.8, 1.0, 3, t=0.0)    # t = 0: pure psi_j
        for j in range(3):
            self.assertTrue(np.allclose(P @ coords[:, j], w[j + 1] * coords[:, j], atol=1e-8))

    def test_alpha_one_is_density_robust_on_uneven_curve(self):
        wins = 0
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X, t = tool.make_uneven_curve(rng)
            L = t.max()
            f = lambda g: np.cos(np.pi * g / L)
            c = {a: tool.corr_with_reference_on_uniform_grid(tool.diffusion_map(X, 0.02, a, 2)[0][:, 0], t, f) for a in (0.0, 0.5, 1.0)}
            self.assertGreater(c[1.0], 0.97)
            self.assertLess(c[0.0], c[1.0] - 0.03)
            wins += c[1.0] > c[0.5] > c[0.0]
            m1 = tool.midpoint_fraction(tool.diffusion_map(X, 0.02, 1.0, 2)[0][:, 0], t)
            m0 = tool.midpoint_fraction(tool.diffusion_map(X, 0.02, 0.0, 2)[0][:, 0], t)
            self.assertLess(abs(m1 - 0.5), abs(m0 - 0.5))
        self.assertGreaterEqual(wins, 4)

    def test_uniform_density_makes_alpha_irrelevant(self):
        rng = np.random.default_rng(3)
        t = np.sort(rng.random(300))
        X = 1.5 * np.c_[np.cos(t / 1.5), np.sin(t / 1.5)]
        a = tool.diffusion_map(X, 0.01, 0.0, 1)[0][:, 0]
        b = tool.diffusion_map(X, 0.01, 1.0, 1)[0][:, 0]
        self.assertGreater(abs(np.corrcoef(a, b)[0, 1]), 0.99)

    def test_ordering_recovered(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X, t = tool.make_uneven_curve(rng)
            c = tool.diffusion_map(X, 0.02, 1.0, 2)[0]
            self.assertGreater(tool.spearman_abs(c[:, 0], t), 0.99)

    def test_demo(self):
        out = tool.run_demo(2)
        self.assertGreater(out["by_alpha"]["alpha_1.0"]["abs_corr_psi1_with_cos_pi_t_over_L_uniform_in_arclength"], 0.97)


if __name__ == "__main__":
    unittest.main()
