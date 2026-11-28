import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("devmodels_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestCriticalBirthDeath(unittest.TestCase):
    def test_pmf_is_normalised_with_mean_one(self):
        n = np.arange(0, 20000)
        for x in (0.5, 3.0, 25.0):
            p = tool.clone_size_pmf(n, x)
            self.assertAlmostEqual(p.sum(), 1.0, places=6)
            self.assertAlmostEqual((n * p).sum(), 1.0, places=4)

    def test_survival_and_linear_growth_of_survivors(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            xs = [2.0, 8.0]
            sizes = tool.simulate_clones(rng, 20000, 1.0, xs)
            for i, x in enumerate(xs):
                s = tool.clone_statistics(sizes[i], x)
                p = 1.0 / (1.0 + x)
                se = np.sqrt(p * (1 - p) / 20000)
                self.assertLess(abs(s["surviving_fraction"] - p), 4 * se)
                surv = sizes[i][sizes[i] > 0]
                se_m = surv.std() / np.sqrt(surv.size)
                self.assertLess(abs(s["mean_surviving_size"] - (1 + x)), 4 * se_m)
                self.assertLess(s["max_abs_pmf_error"], 0.012)

    def test_mean_over_all_clones_is_conserved(self):
        for seed in range(4):
            sizes = tool.simulate_clones(np.random.default_rng(10 + seed), 20000, 1.0, [4.0])[0]
            se = sizes.std() / np.sqrt(sizes.size)
            self.assertLess(abs(sizes.mean() - 1.0), 4 * se)

    def test_time_scales_with_rate(self):
        # only r t matters: rate 2 observed at t gives the same law as rate 1 at 2t
        a = tool.simulate_clones(np.random.default_rng(1), 30000, 2.0, [1.5])[0]
        b = tool.clone_size_pmf(np.arange(0, 4), 3.0)
        emp = np.array([np.mean(a == k) for k in range(4)])
        self.assertLess(np.max(np.abs(emp - b)), 0.01)

    def test_survivor_sizes_approach_exponential_scaling(self):
        sizes = tool.simulate_clones(np.random.default_rng(3), 40000, 1.0, [30.0])[0]
        surv = sizes[sizes > 0].astype(float)
        z = surv / surv.mean()
        self.assertAlmostEqual(z.std(), np.sqrt(30 / 31), delta=0.06)
        self.assertAlmostEqual(np.mean(z > 1.0), np.exp(-1.0), delta=0.04)


class TestMoranRing(unittest.TestCase):
    def test_monoclonal_and_fixation_one_over_N(self):
        for seed, n_stem in ((0, 4), (1, 6), (2, 8)):
            lab, trace = tool.moran_ring(np.random.default_rng(seed), 3000, n_stem, 200000, 20)
            self.assertTrue(np.all(lab == lab[:, :1]))                  # every crypt monoclonal
            winners = np.bincount(lab[:, 0], minlength=n_stem) / 3000
            se = np.sqrt((1 / n_stem) * (1 - 1 / n_stem) / 3000)
            self.assertLess(np.max(np.abs(winners - 1 / n_stem)), 4 * se)
            clones = [q[1] for q in trace]
            self.assertTrue(all(b <= a + 1e-12 for a, b in zip(clones, clones[1:])))   # labels are only lost
            self.assertEqual(clones[-1], 1.0)

    def test_labelled_fraction_is_a_martingale(self):
        for seed in range(3):
            _, trace = tool.moran_ring(np.random.default_rng(20 + seed), 4000, 8, 400, 40)
            for q in trace:
                self.assertLess(abs(q[3] - 1 / 8), 4 * np.sqrt(0.125 * 0.875 / 4000) + 1e-9)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertEqual(out["item"], "167-neutral-clonal-drift")


if __name__ == "__main__":
    unittest.main()
