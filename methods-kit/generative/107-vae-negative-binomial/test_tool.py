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
import math


class TestNBVAE(unittest.TestCase):
    def test_gradient_check_full_elbo(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, cl, size = tool.make_counts(rng, n=25, g=8, k=2)
            vae = tool.NBVAE(8, 2, 6, rng)
            for p in vae.params:
                p += 0.1 * rng.normal(size=p.shape)
            eps = rng.normal(size=(25, 2))
            for beta in (1.0, 0.3):
                loss, grads = vae.elbo_and_grads(x, size, eps, beta=beta)
                f = lambda params: vae.elbo_and_grads(x, size, eps, params=params, beta=beta)[0]
                self.assertLess(max_rel_grad_err(f, vae.params, grads, n_check=80, seed=seed), 1e-4)

    def test_kl_closed_form(self):
        # KL(N(m, v) || N(0, 1)) = 0.5 (m^2 + v - 1 - log v): zero iff m = 0, v = 1
        rng = np.random.default_rng(0)
        x, cl, size = tool.make_counts(rng, n=10, g=5, k=2)
        vae = tool.NBVAE(5, 2, 4, rng)
        eps = rng.normal(size=(10, 2))
        l1 = vae.elbo_and_grads(x, size, eps, beta=1.0)[0]
        l0 = vae.elbo_and_grads(x, size, eps, beta=0.0)[0]
        out = tool.mlp_forward(vae.enc, np.log1p(x / size[:, None]))[0]
        m, lv = out[:, :2], out[:, 2:]
        kl = np.mean(0.5 * np.sum(m ** 2 + np.exp(lv) - 1 - lv, 1))
        self.assertAlmostEqual(l1 - l0, float(kl), places=10)

    def test_training_improves_elbo_and_separates_types(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, cl, size = tool.make_counts(rng, n=240, g=16, k=3)
            vae = tool.NBVAE(16, 3, 16, rng)
            before = vae.elbo_and_grads(x, size, rng.normal(size=(240, 3)))[0]
            tool.train(vae, x, size, rng, epochs=300)
            after = vae.elbo_and_grads(x, size, rng.normal(size=(240, 3)))[0]
            self.assertLess(after, before - 0.2 * abs(before))
            self.assertGreater(tool.silhouette_like(vae.encode(x, size), cl), 0.2)

    def test_prior_samples_have_realistic_gene_means(self):
        rng = np.random.default_rng(1)
        x, cl, size = tool.make_counts(rng, n=300, g=16, k=3)
        vae = tool.NBVAE(16, 3, 16, rng)
        tool.train(vae, x, size, rng, epochs=400)
        xs = vae.sample(600, rng, size=np.ones(600))
        a, b = np.log1p(xs.mean(0)), np.log1p((x / size[:, None]).mean(0))
        self.assertGreater(np.corrcoef(a, b)[0, 1], 0.9)

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(1), tool.run_demo(1))


if __name__ == "__main__":
    unittest.main()
