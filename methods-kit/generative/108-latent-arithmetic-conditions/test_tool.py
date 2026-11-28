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


class TestLatentArithmetic(unittest.TestCase):
    def test_shared_effect_is_predicted_well(self):
        for seed in range(3):
            r = tool.evaluate(np.random.default_rng(seed), interaction=False)
            self.assertLess(r["latent_arithmetic_error"], 0.6 * r["no_shift_error"])

    def test_interaction_breaks_global_delta(self):
        for seed in range(3):
            r = tool.evaluate(np.random.default_rng(seed), interaction=True)
            # a global shift moves the held-out type the wrong way: worse than doing nothing
            self.assertGreater(r["latent_arithmetic_error"], 2.0 * r["no_shift_error"])
            # a type-specific shift fixes most of it (not all: the decoder never saw this region)
            self.assertLess(r["oracle_type_specific_error"], 0.9 * r["no_shift_error"])
            self.assertLess(3.0 * r["oracle_type_specific_error"], r["latent_arithmetic_error"])

    def test_simulated_effect_structure(self):
        x, ct, cd, eff = tool.simulate(np.random.default_rng(0), interaction=True)
        d0 = x[(ct == 0) & (cd == 1)].mean(0) - x[(ct == 0) & (cd == 0)].mean(0)
        d1 = x[(ct == 1) & (cd == 1)].mean(0) - x[(ct == 1) & (cd == 0)].mean(0)
        self.assertTrue(np.allclose(d0, eff, atol=0.15))
        self.assertTrue(np.allclose(d1, -eff, atol=0.15))

    def test_zero_delta_reconstructs(self):
        rng = np.random.default_rng(1)
        x, ct, cd, _ = tool.simulate(rng)
        ae = tool.AE(15, 3, 16, rng)
        ae.train(x, epochs=800)
        self.assertLess(tool.mse(ae.decode(ae.encode(x)), x), 0.5 * np.mean((x - x.mean(0)) ** 2))

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(1), tool.run_demo(1))


if __name__ == "__main__":
    unittest.main()
