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


class TestFlowMatching(unittest.TestCase):
    def test_gradient_check(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            params = tool.mlp_init(rng, [3, 10, 10, 2])
            xt, t, target = tool.cfm_batch(rng, tool.three_states(rng, 30), sigma=0.05)
            _, grads = tool.cfm_loss_and_grads(params, xt, t, target)
            f = lambda p: tool.cfm_loss_and_grads(p, xt, t, target)[0]
            self.assertLess(max_rel_grad_err(f, params, grads, n_check=60, seed=seed), 1e-6)

    def test_closed_form_field_transports_noise_to_target(self):
        # integrating the exact Gaussian CFM field maps N(0,1) onto N(mu, s^2)
        for seed, (mu, s) in enumerate([(1.5, 0.5), (-2.0, 1.3), (0.3, 0.2)]):
            rng = np.random.default_rng(seed)
            x0 = rng.normal(size=(20000, 1))
            x1 = tool.integrate(lambda x, t: tool.gaussian_optimal_velocity(x, t, mu, s), x0, steps=200)
            self.assertAlmostEqual(float(x1.mean()), mu + s * float(x0.mean()), delta=1e-3)
            self.assertAlmostEqual(float(x1.std()), s * float(x0.std()), delta=2e-3 * max(1.0, s))

    def test_closed_form_field_minimises_the_cfm_loss(self):
        # the conditional-mean field beats nearby perturbed fields on the regression loss
        rng = np.random.default_rng(4)
        mu, s = 1.0, 0.6
        x1 = mu + s * rng.normal(size=(200000, 1))
        xt, t, target = tool.cfm_batch(rng, x1)
        best = np.mean((tool.gaussian_optimal_velocity(xt, t[:, None], mu, s) - target) ** 2)
        for a in (0.9, 1.1):
            pert = a * tool.gaussian_optimal_velocity(xt, t[:, None], mu, s)
            self.assertLess(best, np.mean((pert - target) ** 2))

    def test_trained_net_learns_gaussian_field_and_moments(self):
        for seed, (mu, s) in enumerate([(1.5, 0.5), (-1.0, 0.8), (0.5, 0.3)]):
            rng = np.random.default_rng(seed)
            x = mu + s * rng.normal(size=(3000, 1))
            params, _ = tool.train_cfm(x, rng, steps=6000, hidden=32)
            t = rng.uniform(0.05, 0.95, 2000)
            var = (1 - t) ** 2 + t ** 2 * s ** 2
            xt = (t * mu + np.sqrt(var) * rng.normal(size=2000))[:, None]
            vt = tool.gaussian_optimal_velocity(xt, t[:, None], mu, s)
            err = np.sqrt(np.mean((tool.velocity(params, xt, t) - vt) ** 2)) / np.std(vt)
            self.assertLess(err, 0.15)
            xs = tool.sample(params, 4000, rng, d=1)
            self.assertAlmostEqual(float(xs.mean()), mu, delta=0.08)
            self.assertAlmostEqual(float(xs.std()), s, delta=0.08)

    def test_more_euler_steps_do_not_hurt_on_exact_field(self):
        rng = np.random.default_rng(5)
        x0 = rng.normal(size=(5000, 1))
        errs = []
        for k in (1, 4, 16, 64):
            x1 = tool.integrate(lambda x, t: tool.gaussian_optimal_velocity(x, t, 2.0, 0.4), x0, k, "euler")
            errs.append(abs(float(x1.std()) - 0.4 * float(x0.std())))
        self.assertTrue(all(a >= b for a, b in zip(errs, errs[1:])))

    def test_beats_single_gaussian_on_three_states(self):
        for seed in range(2):
            rng = np.random.default_rng(seed + 10)
            xtr, xte = tool.three_states(rng, 1500), tool.three_states(rng, 600)
            params, _ = tool.train_cfm(xtr, rng, steps=4000)
            xs = tool.sample(params, 600, rng)
            gauss = rng.multivariate_normal(xtr.mean(0), np.cov(xtr.T), 600)
            self.assertLess(tool.energy_distance(xs, xte), 0.4 * tool.energy_distance(gauss, xte))
            self.assertLess(np.abs(tool.state_fractions(xs) - tool.STATE_WEIGHTS).max(), 0.06)

    def test_energy_distance_basics(self):
        rng = np.random.default_rng(0)
        a = rng.normal(size=(400, 2))
        self.assertAlmostEqual(tool.energy_distance(a, a), 0.0, places=12)
        self.assertGreater(tool.energy_distance(a, a + 1.0), tool.energy_distance(a, a + 0.3))


if __name__ == "__main__":
    unittest.main()
