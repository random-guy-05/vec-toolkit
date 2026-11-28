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


class TestFlow(unittest.TestCase):
    def _flow(self, seed, d=2, layers=4, jitter=0.3):
        rng = np.random.default_rng(seed)
        fl = tool.Flow(d, layers, 8, rng)
        for p in fl.params:                      # move away from the near-identity initialisation
            p += jitter * rng.normal(size=p.shape)
        return fl, rng

    def test_inverse_is_exact(self):
        for seed in range(4):
            fl, rng = self._flow(seed, d=3 if seed % 2 else 2)
            x = rng.normal(size=(30, fl.d))
            self.assertLess(np.abs(fl.inverse(fl.forward(x)[0]) - x).max(), 1e-9)

    def test_logdet_matches_numerical_jacobian(self):
        for seed in range(4):
            fl, rng = self._flow(seed, d=3 if seed % 2 else 2)
            x = rng.normal(size=(20, fl.d))
            self.assertLess(np.abs(fl.forward(x)[1] - tool.numerical_logdet(fl, x)).max(), 1e-6)

    def test_gradient_check(self):
        for seed in range(3):
            fl, rng = self._flow(seed)
            x = rng.normal(size=(25, 2))
            loss, grads = fl.loss_and_grads(x)
            f = lambda params: fl.loss_and_grads(x, nets=[params[i * 6:(i + 1) * 6] for i in range(len(fl.nets))])[0]
            self.assertLess(max_rel_grad_err(f, fl.params, grads, n_check=60, seed=seed), 1e-5)

    def test_density_integrates_to_one(self):
        # a moderate jitter keeps the tails light enough for a finite grid to hold the mass
        for seed in range(4):
            fl, rng = self._flow(seed, jitter=0.1)
            g = np.linspace(-12, 12, 301)
            X = np.array(np.meshgrid(g, g)).reshape(2, -1).T
            mass = np.exp(fl.log_prob(X)).sum() * (g[1] - g[0]) ** 2
            self.assertAlmostEqual(float(mass), 1.0, delta=0.01)

    def test_training_beats_gaussian_on_moons(self):
        for seed in range(2):
            rng = np.random.default_rng(seed)
            xtr, xte = tool.moons(rng, 400), tool.moons(rng, 400)
            fl = tool.Flow(2, 6, 32, rng)
            hist = tool.train(fl, xtr, epochs=1000)
            self.assertLess(hist[-1], hist[0] - 0.5)
            self.assertLess(-fl.log_prob(xte).mean(), tool.gaussian_nll(xtr, xte) - 0.3)

    def test_samples_land_near_the_data(self):
        rng = np.random.default_rng(3)
        xtr = tool.moons(rng, 400)
        fl = tool.Flow(2, 6, 32, rng)
        tool.train(fl, xtr, epochs=1000)
        xs = fl.sample(500, rng)
        d = np.sqrt(((xs[:, None, :] - xtr[None]) ** 2).sum(2)).min(1)
        self.assertLess(np.median(d), 0.1)

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(1), tool.run_demo(1))


if __name__ == "__main__":
    unittest.main()
