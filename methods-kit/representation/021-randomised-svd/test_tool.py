import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestRandomizedSVD(unittest.TestCase):
    def test_exact_for_low_rank(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            A = rng.standard_normal((300, 6)) @ rng.standard_normal((6, 80))
            U, s, Vt = tool.randomized_svd(A, 6, oversample=5, n_iter=0, seed=seed)
            self.assertLess(np.linalg.norm(A - (U * s) @ Vt) / np.linalg.norm(A), 1e-10)
            self.assertTrue(np.allclose(s, np.linalg.svd(A, compute_uv=False)[:6]))

    def test_orthonormal_factors(self):
        rng = np.random.default_rng(0)
        A, _ = tool.make_matrix(rng, 400, 120)
        U, s, Vt = tool.randomized_svd(A, 8, seed=1)
        self.assertTrue(np.allclose(U.T @ U, np.eye(8), atol=1e-10))
        self.assertTrue(np.allclose(Vt @ Vt.T, np.eye(8), atol=1e-10))
        self.assertTrue(np.all(np.diff(s) <= 1e-12))

    def test_never_beats_optimal_and_power_iterations_help(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            A, _ = tool.make_matrix(rng, 500, 150)
            sv = np.linalg.svd(A, compute_uv=False)
            k = 10
            errs = []
            for q in (0, 2, 5):
                U, s, Vt = tool.randomized_svd(A, k, oversample=10, n_iter=q, seed=seed)
                errs.append(tool.spectral_norm_error(A, U, s, Vt))
            self.assertTrue(all(e >= sv[k] - 1e-9 for e in errs))   # Eckart-Young floor
            self.assertLess(errs[2], errs[0])
            self.assertLess(errs[2], 1.05 * sv[k])

    def test_frobenius_bound_in_expectation(self):
        rng = np.random.default_rng(3)
        A, _ = tool.make_matrix(rng, 400, 150)
        sv = np.linalg.svd(A, compute_uv=False)
        k, p = 8, 6
        errs = []
        for seed in range(30):
            Q = tool.randomized_range_finder(A, k + p, 0, seed)
            errs.append(np.linalg.norm(A - Q @ (Q.T @ A)))
        self.assertLessEqual(np.mean(errs), tool.halko_frobenius_bound(sv, k, p))
        self.assertGreaterEqual(min(errs), tool.frobenius_tail(sv, k + p) - 1e-9)

    def test_more_oversampling_not_worse_on_average(self):
        rng = np.random.default_rng(5)
        A, _ = tool.make_matrix(rng, 400, 150)
        def mean_err(p):
            e = []
            for seed in range(12):
                U, s, Vt = tool.randomized_svd(A, 10, oversample=p, n_iter=0, seed=seed)
                e.append(tool.spectral_norm_error(A, U, s, Vt))
            return np.mean(e)
        self.assertLess(mean_err(20), mean_err(0))

    def test_demo(self):
        out = tool.run_demo(2)
        self.assertLess(out["by_power_iterations"]["n_iter_4"]["spectral_error_over_optimal"], 1.1)


if __name__ == "__main__":
    unittest.main()
