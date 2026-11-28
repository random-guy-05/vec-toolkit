import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestFineTuning(unittest.TestCase):
    def test_spearman_closed_form_and_invariance(self):
        rng = np.random.default_rng(0)
        x, y = rng.normal(size=(1, 30)), rng.normal(size=(1, 30))
        rho = tool.spearman_scores(x, y)[0, 0]
        d = tool.rankdata(x[0]) - tool.rankdata(y[0])
        self.assertAlmostEqual(rho, 1 - 6 * (d ** 2).sum() / (30 * (30 ** 2 - 1)), places=10)
        self.assertAlmostEqual(tool.spearman_scores(np.exp(x), y)[0, 0], rho, places=10)   # monotone transform
        self.assertAlmostEqual(tool.spearman_scores(x, x)[0, 0], 1.0, places=10)
        self.assertAlmostEqual(tool.spearman_scores(-x, x)[0, 0], -1.0, places=10)

    def test_ties_get_average_ranks(self):
        np.testing.assert_allclose(tool.rankdata(np.array([3.0, 1.0, 3.0, 2.0])), [3.5, 1.0, 3.5, 2.0])

    def test_gene_selection_finds_planted_genes(self):
        rng = np.random.default_rng(1)
        R = rng.normal(0, 0.05, (3, 100))
        R[0, :5] += 3
        R[1, 5:10] += 3
        R[2, 10:15] += 3
        g = tool.select_genes(R, [0, 1, 2], 5)
        self.assertTrue(set(range(15)) <= set(g.tolist()))
        g2 = tool.select_genes(R, [0, 1], 5)
        self.assertTrue(set(range(10)) <= set(g2.tolist()))

    def test_fine_tuning_helps_when_siblings_are_close(self):
        gains = []
        for seed in range(5):
            R, Q, y = tool.make_reference_and_query(np.random.default_rng(seed), n_families=6)
            lab, rounds, first = tool.annotate(Q, R)
            gains.append((lab == y).mean() - (first == y).mean())
            self.assertGreater(rounds.mean(), 0.5)
            self.assertEqual((lab // 3 == y // 3).mean(), 1.0)       # family is never lost
        self.assertGreater(np.mean(gains), 0.05)
        self.assertGreater(min(gains), 0.0)

    def test_gain_grows_with_reference_size(self):
        small, large = [], []
        for seed in range(4):
            for nf, store in ((2, small), (8, large)):
                R, Q, y = tool.make_reference_and_query(np.random.default_rng(seed), n_families=nf)
                lab, _, first = tool.annotate(Q, R)
                store.append((lab == y).mean() - (first == y).mean())
        self.assertGreater(np.mean(large), np.mean(small) + 0.03)

    def test_easy_case_is_already_correct(self):
        R, Q, y = tool.make_reference_and_query(np.random.default_rng(3), noise=0.4)
        lab, _, first = tool.annotate(Q, R)
        self.assertGreater((first == y).mean(), 0.95)
        self.assertGreater((lab == y).mean(), 0.95)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertGreaterEqual(out["after_fine_tuning"]["accuracy"], out["first_round"]["accuracy"])


if __name__ == "__main__":
    unittest.main()
