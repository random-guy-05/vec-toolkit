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


class TestGMMPCA(unittest.TestCase):
    def test_em_loglik_monotone(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            z = np.vstack([rng.normal(0, 1, (150, 3)), rng.normal(4, 0.7, (150, 3))])
            _, trace = tool.gmm_fit(z, 2, rng)
            self.assertTrue(np.all(np.diff(trace) > -1e-6))

    def test_recovers_planted_mixture(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            means = np.array([[0, 0], [5, 0], [0, 6]], float)
            cov = np.array([[1, 0.6], [0.6, 1]])
            n = [300, 200, 100]
            z = np.vstack([rng.multivariate_normal(m, cov, c) for m, c in zip(means, n)])
            gm, _ = tool.gmm_fit(z, 3, rng)
            order = np.argsort(gm["mean"][:, 0] + 10 * gm["mean"][:, 1])
            self.assertLess(np.abs(gm["mean"][order] - means).max(), 0.35)
            self.assertLess(np.abs(gm["w"][order] - np.array(n) / 600).max(), 0.06)
            for j in order:
                self.assertLess(np.abs(gm["cov"][j] - cov).max(), 0.35)

    def test_pca_full_rank_decode_is_exact_and_low_rank_is_optimal(self):
        rng = np.random.default_rng(0)
        y = rng.normal(size=(80, 10)) @ rng.normal(size=(10, 10))
        full = tool.pca_fit(y, 10)
        self.assertTrue(np.allclose(tool.pca_decode(full, tool.pca_encode(full, y)), y))
        p3 = tool.pca_fit(y, 3)
        err = np.sum((tool.pca_decode(p3, tool.pca_encode(p3, y)) - y) ** 2)
        self.assertAlmostEqual(float(err), float(np.sum(p3["sv"][3:] ** 2)), places=6)

    def test_bic_picks_planted_number_of_components(self):
        picks = []
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, cl, size = tool.make_data(rng, n=500)
            p = tool.pca_fit(tool.normalise(x, size), 4)
            z = tool.pca_encode(p, tool.normalise(x, size))
            bic = {k: -2 * tool.gmm_loglik(tool.gmm_fit(z, k, np.random.default_rng(k))[0], z) + (k * 14 + k - 1) * np.log(len(z))
                   for k in (1, 2, 3, 4, 5)}
            picks.append(min(bic, key=bic.get))
        self.assertGreaterEqual(sum(k == 3 for k in picks), 2)

    def test_generated_cells_keep_cluster_means_and_gene_correlations(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, cl, size = tool.make_data(rng)
            model = tool.fit_generator(x, size, n_pc=6, k=3, rng=rng)
            ys, comp = tool.generate(model, len(x), rng, size=size)
            self.assertEqual(ys.shape, x.shape)
            real = np.log1p(x / size[:, None])
            sim = np.log1p(ys / size[:, None])
            self.assertGreater(tool.corr_of_corr(real, sim), 0.6)
            self.assertAlmostEqual(float((ys / size[:, None]).mean() / (x / size[:, None]).mean()), 1.0, delta=0.06)
            self.assertLess(abs(float(real.mean() - sim.mean())), 0.2)   # noise is added twice, so log means sit a little low
            ind = np.log1p(rng.poisson(size[:, None] * (x.sum(0) / size.sum())[None, :]).astype(float) / size[:, None])
            self.assertGreater(tool.corr_of_corr(real, sim), tool.corr_of_corr(real, ind) + 0.2)

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(1), tool.run_demo(1))


if __name__ == "__main__":
    unittest.main()
