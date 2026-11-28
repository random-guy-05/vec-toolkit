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


class TestSimulator(unittest.TestCase):
    def test_shapes_and_determinism(self):
        a = tool.simulate_counts(np.random.default_rng(3), n_cells=100, n_genes=80)
        b = tool.simulate_counts(np.random.default_rng(3), n_cells=100, n_genes=80)
        self.assertEqual(a["counts"].shape, (100, 80))
        self.assertTrue(np.array_equal(a["counts"], b["counts"]))
        self.assertTrue(np.all(a["counts"] >= 0) and np.all(a["counts"] == np.round(a["counts"])))
        self.assertTrue(np.all(np.isnan(a["t"][a["group"] != 0])))

    def test_counts_match_nb_moments(self):
        # with a huge number of cells the mean of x / mu is 1 and var matches mu + mu^2/theta
        sim = tool.simulate_counts(np.random.default_rng(0), n_cells=6000, n_genes=60, n_groups=2,
                                   markers_per_group=10, n_path_genes=10)
        r = sim["counts"] / sim["mu"]
        self.assertAlmostEqual(float(np.mean(r)), 1.0, delta=0.02)
        z = (sim["counts"] - sim["mu"]) ** 2 / (sim["mu"] + sim["mu"] ** 2 / sim["theta"][None, :])
        self.assertAlmostEqual(float(z.mean()), 1.0, delta=0.05)

    def test_planted_markers_recovered(self):
        for seed in range(4):
            sim = tool.simulate_counts(np.random.default_rng(seed), n_cells=1500, n_genes=150)
            g, mk = sim["group"], sim["marker_of"]
            lfc = tool.mean_lfc(sim["counts"], sim["size"], g == 2, g != 2)
            self.assertLess(abs(np.median(lfc[mk == 2]) - 1.5), 0.3)
            self.assertLess(abs(np.median(lfc[mk < 0])), 0.25)

    def test_path_genes_follow_pseudotime(self):
        for seed in range(3):
            sim = tool.simulate_counts(np.random.default_rng(seed), n_cells=2000, n_genes=150)
            p = sim["group"] == 0
            t, x, size = sim["t"], sim["counts"], sim["size"]
            sigmoid_like = []
            for gene in sim["path_genes"]:
                sigmoid_like.append(abs(tool.spearman(t[p], x[p, gene] / size[p])))
            others = [abs(tool.spearman(t[p], x[p, j] / size[p])) for j in range(150)
                      if j not in set(sim["path_genes"]) and sim["marker_of"][j] < 0][:50]
            self.assertGreater(np.max(sigmoid_like), 0.4)
            self.assertGreater(np.mean(sigmoid_like), np.mean(others) + 0.05)

    def test_batch_effect_recovered_and_absent_when_zero(self):
        sim = tool.simulate_counts(np.random.default_rng(1), n_cells=4000, n_genes=100, batch_sd=0.5)
        g, b = sim["group"], sim["batch"]
        m = g == 1
        est = tool.mean_lfc(sim["counts"], sim["size"], m & (b == 1), m & (b == 0))
        truth = sim["batch_effect"][1] - sim["batch_effect"][0]
        self.assertGreater(np.corrcoef(est, truth)[0, 1], 0.9)
        sim0 = tool.simulate_counts(np.random.default_rng(1), n_cells=4000, n_genes=100, batch_sd=0.0)
        self.assertTrue(np.all(sim0["batch_effect"] == 0))

    def test_depth_changes_sparsity(self):
        lo = tool.simulate_counts(np.random.default_rng(2), mean_log_depth=-1.5)["counts"]
        hi = tool.simulate_counts(np.random.default_rng(2), mean_log_depth=1.0)["counts"]
        self.assertGreater((lo == 0).mean(), (hi == 0).mean() + 0.1)


if __name__ == "__main__":
    unittest.main()
