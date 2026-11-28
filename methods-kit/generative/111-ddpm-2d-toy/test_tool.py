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


class TestDDPM(unittest.TestCase):
    def test_gradient_check(self):
        sched = tool.Schedule(T=50)
        for seed in range(3):
            rng = np.random.default_rng(seed)
            params = tool.mlp_init(rng, [10, 12, 12, 2])
            x0 = tool.branching_cells(rng, 30)
            t = rng.integers(1, 51, size=30)
            eps = rng.normal(size=x0.shape)
            _, grads = tool.ddpm_loss_and_grads(params, x0, t, eps, sched)
            f = lambda p: tool.ddpm_loss_and_grads(p, x0, t, eps, sched)[0]
            self.assertLess(max_rel_grad_err(f, params, grads, n_check=60, seed=seed), 1e-6)

    def test_one_shot_forward_matches_step_by_step_chain(self):
        # q(x_t | x0) in closed form agrees with running q(x_s | x_{s-1}) t times
        for seed, T in enumerate([30, 100]):
            rng = np.random.default_rng(seed)
            sched = tool.Schedule(T=T)
            x0 = np.full((40000, 1), 1.7)
            x = x0.copy()
            for t in range(1, T + 1):
                x = np.sqrt(1 - sched.beta[t - 1]) * x + np.sqrt(sched.beta[t - 1]) * rng.normal(size=x.shape)
                if t in (T // 3, T):
                    ab = sched.abar[t - 1]
                    self.assertAlmostEqual(float(x.mean()), 1.7 * np.sqrt(ab), delta=0.02)
                    self.assertAlmostEqual(float(x.var()), 1 - ab, delta=0.02)
            one = tool.q_sample(sched, x0, np.full(40000, T), rng.normal(size=x0.shape))
            self.assertAlmostEqual(float(one.var()), float(x.var()), delta=0.03)

    def test_schedule_ends_near_pure_noise(self):
        sched = tool.Schedule()
        self.assertLess(sched.abar[-1], 0.01)
        self.assertTrue(np.all(np.diff(sched.abar) < 0))
        self.assertTrue(np.all(sched.beta_tilde <= sched.beta + 1e-15))

    def test_oracle_noise_predictor_recovers_gaussian_data(self):
        # with the exact E[eps | x_t], ancestral sampling returns the data distribution
        sched = tool.Schedule()
        for seed, (mu, s) in enumerate([(1.5, 0.5), (-1.0, 1.2), (0.3, 0.2)]):
            rng = np.random.default_rng(seed)
            x = tool.ancestral_sample(tool.gaussian_oracle_eps(mu, s, sched), sched, 30000, 1, rng)
            self.assertAlmostEqual(float(x.mean()), mu, delta=0.03 + 0.02 * abs(mu))
            self.assertAlmostEqual(float(x.std()), s, delta=0.02 + 0.03 * s)

    def test_oracle_is_the_mse_optimal_noise_estimate(self):
        sched = tool.Schedule()
        rng = np.random.default_rng(3)
        mu, s = 0.8, 0.4
        x0 = mu + s * rng.normal(size=(100000, 1))
        t = rng.integers(1, sched.T + 1, size=100000)
        eps = rng.normal(size=x0.shape)
        xt = tool.q_sample(sched, x0, t, eps)
        e = tool.gaussian_oracle_eps(mu, s, sched)(xt, t)
        base = np.mean((e - eps) ** 2)
        for a in (0.9, 1.1):
            self.assertLess(base, np.mean((a * e - eps) ** 2))

    def test_trained_model_beats_gaussian_on_branching_cells(self):
        sched = tool.Schedule()
        for seed in range(2):
            rng = np.random.default_rng(seed + 20)
            xtr, xte = tool.branching_cells(rng, 1500), tool.branching_cells(rng, 600)
            params, losses = tool.train_ddpm(xtr, rng, sched, steps=5000)
            self.assertLess(np.mean(losses[-200:]), np.mean(losses[:200]) - 0.1)
            xs = tool.ancestral_sample(lambda x, t: tool.eps_net(params, x, t, sched.T)[0], sched, 600, 2, rng)
            gauss = rng.multivariate_normal(xtr.mean(0), np.cov(xtr.T), 600)
            self.assertLess(tool.energy_distance(xs, xte), 0.5 * tool.energy_distance(gauss, xte))
            self.assertLess(tool.off_structure_fraction(xs, xtr), 0.05)
            self.assertGreater(tool.off_structure_fraction(gauss, xtr), 0.15)


if __name__ == "__main__":
    unittest.main()
