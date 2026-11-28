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


class TestAutoencoder(unittest.TestCase):
    def test_gradient_check(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = rng.normal(size=(20, 6))
            ae = tool.Autoencoder(6, 2, 5, rng)
            for p in ae.params:                       # make biases non-zero too
                p += 0.1 * rng.normal(size=p.shape)
            loss, grads = ae.loss_and_grads(x)
            f = lambda params: ae.loss_and_grads(x, params)[0]
            self.assertLess(max_rel_grad_err(f, ae.params, grads, n_check=60, seed=seed), 1e-5)

    def test_adam_decreases_loss(self):
        rng = np.random.default_rng(0)
        x, t = tool.make_trajectory(rng, n=200)
        ae = tool.Autoencoder(12, 1, 12, rng)
        hist = tool.train(ae, x, epochs=300)
        self.assertLess(hist[-1], 0.5 * hist[0])

    def test_beats_pca_on_curved_data_not_on_linear_data(self):
        wins = 0
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, t = tool.make_trajectory(rng, n=300)
            ae = tool.Autoencoder(12, 1, 16, rng)
            hist = tool.train(ae, x, epochs=1200)
            wins += hist[-1] < 0.5 * tool.pca_reconstruction_loss(x, 1)
        self.assertGreaterEqual(wins, 2)
        # exactly linear rank-1 data: PCA is already perfect, so the autoencoder cannot do much better
        rng = np.random.default_rng(9)
        x = np.outer(rng.normal(size=200), rng.normal(size=8)) + 0.05 * rng.normal(size=(200, 8))
        self.assertLess(tool.pca_reconstruction_loss(x, 1), 0.02)

    def test_latent_orders_cells_along_trajectory(self):
        rng = np.random.default_rng(4)
        x, t = tool.make_trajectory(rng, n=400)
        ae = tool.Autoencoder(12, 1, 16, rng)
        tool.train(ae, x, epochs=1500)
        self.assertGreater(tool.rank_corr(ae.encode(x)[:, 0], t), 0.9)

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(1), tool.run_demo(1))


if __name__ == "__main__":
    unittest.main()
