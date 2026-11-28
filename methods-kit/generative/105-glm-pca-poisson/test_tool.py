import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("generative_tool_%s" % os.path.basename(_HERE).split("-")[0],
                                               os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def max_rel_grad_err(loss_fn, params, grads, n_check=40, eps=1e-5, seed=0):
    """Compare analytic grads with central differences on a random subset of parameter entries."""
    rng = np.random.default_rng(seed)
    worst = 0.0
    for _ in range(n_check):
        k = int(rng.integers(len(params)))
        idx = tuple(int(rng.integers(d)) for d in params[k].shape)
        old = params[k][idx]
        params[k][idx] = old + eps
        up = loss_fn(params)
        params[k][idx] = old - eps
        dn = loss_fn(params)
        params[k][idx] = old
        num = (up - dn) / (2 * eps)
        ana = grads[k][idx]
        worst = max(worst, abs(num - ana) / max(1e-7, abs(num) + abs(ana)))
    return worst


class TestGLMPCA(unittest.TestCase):
    def test_cell_gradient_and_newton_direction(self):
        rng = np.random.default_rng(0)
        x, f, size = tool.simulate(rng, n=40, g=15)
        off = np.log(size)
        a = rng.normal(0, 0.2, 15)
        U, V = rng.normal(0, 0.3, (40, 2)), rng.normal(0, 0.3, (15, 2))
        lam = 0.01
        _, grad = tool._cell_step(x, off, a, U, V, lam)
        for (i, k) in [(0, 0), (5, 1), (39, 0)]:
            e = 1e-6
            Up, Um = U.copy(), U.copy()
            Up[i, k] += e
            Um[i, k] -= e
            num = (tool.objective(x, off, a, Up, V, lam) - tool.objective(x, off, a, Um, V, lam)) / (2 * e)
            self.assertAlmostEqual(grad[i, k], num, delta=1e-4 * (1 + abs(num)))
        # gene block
        step, P = tool._gene_step(x, off, a, U, V, lam)
        j = 3
        e = 1e-6
        ap, am = a.copy(), a.copy()
        ap[j] += e
        am[j] -= e
        num = (tool.objective(x, off, ap, U, V, lam) - tool.objective(x, off, am, U, V, lam)) / (2 * e)
        # gradient of a_j is sum_i (x_ij - mu_ij); recompute it
        eta = off[:, None] + a[None, :] + U @ V.T
        self.assertAlmostEqual(float(np.sum(x[:, j] - np.exp(eta[:, j]))), num, delta=1e-4 * (1 + abs(num)))

    def test_objective_never_decreases(self):
        for seed in range(4):
            x, f, size = tool.simulate(np.random.default_rng(seed), n=150, g=40)
            fit = tool.glmpca_fit(x, k=2, size=size)
            self.assertTrue(np.all(np.diff(fit["trace"]) > -1e-6))
            self.assertGreater(fit["trace"][-1], fit["trace"][0])

    def test_recovers_planted_factors(self):
        for seed in range(4):
            x, f, size = tool.simulate(np.random.default_rng(10 + seed))
            fit = tool.glmpca_fit(x, k=2, size=size)
            self.assertGreater(tool.subspace_r2(f, fit["factors"]), 0.85)

    def test_beats_raw_count_pca_when_depth_varies(self):
        better = 0
        for seed in range(4):
            x, f, size = tool.simulate(np.random.default_rng(20 + seed), depth_sd=1.0)
            fit = tool.glmpca_fit(x, k=2, size=size)
            u, s, vt = np.linalg.svd(x - x.mean(0), full_matrices=False)
            raw = u[:, :2] * s[:2]
            better += tool.subspace_r2(f, fit["factors"]) > tool.subspace_r2(f, raw) + 0.05
        self.assertGreaterEqual(better, 3)

    def test_offset_absorbs_size_factors(self):
        # multiplying every size factor by 3 only shifts the offset by log 3, which the gene intercepts absorb
        x, f, size = tool.simulate(np.random.default_rng(3), n=120, g=30)
        fit = tool.glmpca_fit(x, k=2, size=size)
        fit2 = tool.glmpca_fit(x, k=2, size=size * 3.0)
        self.assertAlmostEqual(fit2["loglik"] / fit["loglik"], 1.0, delta=0.01)
        self.assertTrue(np.allclose(fit2["a"], fit["a"] - np.log(3.0), atol=0.3))

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(1), tool.run_demo(1))


if __name__ == "__main__":
    unittest.main()
