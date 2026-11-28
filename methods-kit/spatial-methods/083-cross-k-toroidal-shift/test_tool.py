import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("spatial_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestCrossK(unittest.TestCase):
    def test_mean_over_all_shifts_is_pi_r2(self):
        # Averaging K_AB over a fine lattice of translations of B gives pi r^2 (up to lattice error),
        # whatever the internal structure of A and B.
        win = np.array([1.5, 1.0])
        r = np.array([0.1, 0.2, 0.35])
        for seed in range(3):
            rng = np.random.default_rng(seed)
            A = tool.thomas(20, 6, 0.04, win, rng)[1][:60]
            B = tool.thomas(20, 6, 0.04, win, rng)[1][:80]
            gx, gy = np.meshgrid((np.arange(150) + .5) / 150 * win[0], (np.arange(100) + .5) / 100 * win[1])
            ks = [tool.cross_k_torus(A, np.mod(B + np.array([sx, sy]), win), win, r)
                  for sx, sy in zip(gx.ravel()[::7], gy.ravel()[::7])]
            self.assertTrue(np.allclose(np.mean(ks, 0), np.pi * r ** 2, rtol=0.03), (np.mean(ks, 0), np.pi * r ** 2))

    def test_matches_brute_force_loop(self):
        rng = np.random.default_rng(1)
        win = np.array([1.2, 0.8])
        A, B = rng.random((30, 2)) * win, rng.random((25, 2)) * win
        r = np.array([0.1, 0.3])
        cnt = np.zeros(2)
        for a in A:
            for b in B:
                d = np.abs(a - b)
                d = np.minimum(d, win - d)
                cnt += np.hypot(*d) <= r
        self.assertTrue(np.allclose(tool.cross_k_torus(A, B, win, r), win[0] * win[1] * cnt / (30 * 25)))

    def test_shift_preserves_internal_structure(self):
        rng = np.random.default_rng(2)
        win = np.array([1.5, 1.0])
        B = tool.thomas(20, 6, 0.04, win, rng)[1]
        S = tool.shifted(B, win, rng)
        self.assertTrue(np.allclose(np.sort(tool.torus_dist(B, B, win).ravel()), np.sort(tool.torus_dist(S, S, win).ravel())))

    def test_shift_null_controls_error_where_label_shuffle_does_not(self):
        win = np.array([1.5, 1.0])
        r = np.linspace(0.03, 0.2, 5)
        rng = np.random.default_rng(10)
        rej = {"shift": 0, "labels": 0}
        reps = 30
        for _ in range(reps):
            A = tool.thomas(15, 8, 0.05, win, rng)[1]
            B = tool.thomas(15, 8, 0.05, win, rng)[1]
            for k in rej:
                rej[k] += tool.cross_k_test(A, B, win, r, 39, rng, k)["p"] <= 0.05
        self.assertLessEqual(rej["shift"] / reps, 0.2)
        self.assertGreaterEqual(rej["labels"] / reps, 0.4)

    def test_detects_attraction_and_avoidance_with_sign(self):
        win = np.array([1.5, 1.0])
        r = np.linspace(0.03, 0.2, 5)
        for seed in range(3):
            rng = np.random.default_rng(20 + seed)
            par, off = tool.thomas(25, 8, 0.03, win, rng)
            t = tool.cross_k_test(par, off, win, r, 99, rng)
            self.assertLessEqual(t["p"], 0.02)
            self.assertGreater(t["mean_dev"], 0)
            far = rng.random((600, 2)) * win
            far = far[tool.torus_dist(far, par, win).min(1) > 0.08]
            t = tool.cross_k_test(par, far, win, r, 99, rng)
            self.assertLessEqual(t["p"], 0.02)
            self.assertLess(t["mean_dev"], 0)

    def test_p_value_floor_and_guards(self):
        rng = np.random.default_rng(0)
        win = np.array([1.0, 1.0])
        t = tool.cross_k_test(rng.random((30, 2)), rng.random((30, 2)), win, np.array([0.1, 0.2]), 19, rng)
        self.assertGreaterEqual(t["p"], 1 / 20 - 1e-12)
        with self.assertRaises(ValueError):
            tool.cross_k_torus(np.zeros((2, 2)), np.ones((2, 2)) * .5, win, np.array([0.6]))
        with self.assertRaises(ValueError):
            tool.cross_k_test(np.zeros((2, 2)), np.ones((2, 2)) * .5, win, np.array([0.1]), 5, rng, "bogus")


if __name__ == "__main__":
    unittest.main()
