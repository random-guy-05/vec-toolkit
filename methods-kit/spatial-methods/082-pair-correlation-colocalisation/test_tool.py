import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("spatial_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestPairCorrelation(unittest.TestCase):
    def test_kernel_integrates_to_one(self):
        u = np.linspace(-1.5, 1.5, 300001)
        self.assertAlmostEqual(float(np.sum(tool.epanechnikov(u)) * (u[1] - u[0])), 1.0, places=4)

    def test_csr_gives_one_for_auto_and_cross(self):
        win, r, h = (1.5, 1.0), np.array([0.04, 0.08, 0.15, 0.25]), 0.01
        for seed in range(3):
            rng = np.random.default_rng(seed)
            ga, gc = [], []
            for _ in range(30):
                A, B = rng.random((150, 2)) * win, rng.random((200, 2)) * win
                ga.append(tool.pair_correlation(A, A, win, r, h, same=True))
                gc.append(tool.pair_correlation(A, B, win, r, h))
            self.assertTrue(np.all(np.abs(np.mean(ga, 0) - 1) < 0.06), np.mean(ga, 0))
            self.assertTrue(np.all(np.abs(np.mean(gc, 0) - 1) < 0.06), np.mean(gc, 0))

    def test_thomas_closed_forms(self):
        win, kappa, mu, sigma, h = (1.5, 1.0), 30.0, 10.0, 0.03, 0.01
        r = np.array([0.02, 0.04, 0.06, 0.09])
        rng = np.random.default_rng(1)
        cross, auto = [], []
        for _ in range(40):
            A, B = tool.thomas_with_parents(kappa, mu, sigma, win, rng)
            cross.append(tool.pair_correlation(A, B, win, r, h))
            auto.append(tool.pair_correlation(B, B, win, r, h, same=True))
        self.assertTrue(np.allclose(np.mean(cross, 0), tool.g_parent_offspring(r, kappa, sigma), rtol=0.15))
        self.assertTrue(np.allclose(np.mean(auto, 0), tool.g_thomas_auto(r, kappa, sigma), rtol=0.15))

    def test_avoidance_and_attraction_directions(self):
        win, r, h = (1.5, 1.0), np.array([0.02, 0.04]), 0.01
        for seed in range(4):
            rng = np.random.default_rng(seed)
            A, B = tool.thomas_with_parents(30.0, 10.0, 0.03, win, rng)
            C = rng.random((800, 2)) * win
            C = C[np.sqrt(((C[:, None, :] - A[None]) ** 2).sum(2)).min(1) > 0.05]
            self.assertTrue(np.all(tool.pair_correlation(A, B, win, r, h) > 2.5))
            self.assertTrue(np.all(tool.pair_correlation(A, C, win, r, h) < 0.05))

    def test_cross_g_is_nearly_symmetric(self):
        # g_AB and g_BA sum over the same unordered pairs; they differ only through the edge weights
        rng = np.random.default_rng(2)
        win, r, h = (1.0, 1.0), np.array([0.05, 0.1]), 0.01
        A, B = rng.random((300, 2)) * win, rng.random((300, 2)) * win
        a, b = tool.pair_correlation(A, B, win, r, h), tool.pair_correlation(B, A, win, r, h)
        self.assertTrue(np.allclose(a, b, rtol=0.2))

    def test_range_guard(self):
        with self.assertRaises(ValueError):
            tool.pair_correlation(np.zeros((3, 2)), np.ones((3, 2)), (1.0, 1.0), np.array([0.5]), 0.05)


if __name__ == "__main__":
    unittest.main()
