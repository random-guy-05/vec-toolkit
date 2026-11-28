import importlib.util
import itertools
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _ap_loop(scores, labels):
    """Textbook loop over a strict ranking (no ties)."""
    order = np.argsort(-scores)
    tp, total = 0, 0.0
    for k, i in enumerate(order, 1):
        if labels[i]:
            tp += 1
            total += tp / k
    return total / labels.sum()


class TestAupr(unittest.TestCase):
    def test_perfect_and_worst_rankings(self):
        y = np.array([1, 0, 0, 1, 0, 0, 0, 0], bool)
        self.assertAlmostEqual(tool.average_precision(y.astype(float), y), 1.0)
        self.assertAlmostEqual(tool.auroc(y.astype(float), y), 1.0)
        # positives ranked last in a strict ranking: precision at their ranks is 1/7 and 2/8
        self.assertAlmostEqual(tool.average_precision(-np.arange(8.0), np.arange(8) >= 6), (1 / 7 + 2 / 8) / 2, places=12)

    def test_matches_textbook_loop(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            y = rng.random(300) < 0.1
            s = rng.normal(size=300) + 1.2 * y
            self.assertAlmostEqual(tool.average_precision(s, y), _ap_loop(s, y), places=12)

    def test_ties_enter_together(self):
        y = np.array([1, 0, 1, 0, 0, 0], bool)
        self.assertAlmostEqual(tool.average_precision(np.zeros(6), y), 2 / 6, places=12)   # density
        self.assertAlmostEqual(tool.auroc(np.zeros(6), y), 0.5, places=12)
        # two tied scores, positive first or last in the input: same answer
        s = np.array([2.0, 1.0, 1.0, 0.0])
        a = tool.average_precision(s, np.array([0, 1, 0, 0], bool))
        b = tool.average_precision(s, np.array([0, 0, 1, 0], bool))
        self.assertAlmostEqual(a, b, places=12)
        self.assertAlmostEqual(a, 1 / 3, places=12)

    def test_monotone_transform_invariance(self):
        rng = np.random.default_rng(0)
        y = rng.random(500) < 0.05
        s = rng.normal(size=500) + y
        self.assertAlmostEqual(tool.average_precision(s, y), tool.average_precision(np.exp(3 * s) + 7, y), places=12)

    def test_expected_random_ap_by_exact_enumeration(self):
        N, P = 8, 3
        vals = []
        for pos in itertools.combinations(range(N), P):          # every placement of positives in a ranking
            y = np.zeros(N, bool)
            y[list(pos)] = True
            vals.append(tool.average_precision(-np.arange(N, dtype=float), y))
        self.assertAlmostEqual(np.mean(vals), tool.expected_ap_random(N, P), places=12)

    def test_random_ranking_near_density(self):
        rng = np.random.default_rng(1)
        y = rng.random(4950) < 0.02
        sims = [tool.average_precision(rng.normal(size=len(y)), y) for _ in range(150)]
        e = tool.expected_ap_random(len(y), y.sum())
        self.assertAlmostEqual(np.mean(sims), e, delta=0.004)
        self.assertAlmostEqual(e, y.mean(), delta=0.005)

    def test_auroc_stable_aupr_moves_with_density(self):
        au, ap = [], []
        for d in (0.01, 0.05, 0.25):
            a_, p_ = [], []
            for seed in range(4):
                rng = np.random.default_rng(seed)
                T = tool.simulate_truth(rng, 80, d)
                s, y = tool.edge_vectors(tool.noisy_scores(rng, T, 2.0), T)
                a_.append(tool.auroc(s, y))
                p_.append(tool.average_precision(s, y))
            au.append(np.mean(a_))
            ap.append(np.mean(p_))
        self.assertLess(max(au) - min(au), 0.04)
        self.assertTrue(ap[0] < ap[1] < ap[2])
        self.assertGreater(ap[2] - ap[0], 0.3)

    def test_trapezoid_close_to_ap_and_edge_vectors(self):
        rng = np.random.default_rng(2)
        y = rng.random(1000) < 0.03
        s = rng.normal(size=1000) + 1.5 * y
        self.assertAlmostEqual(tool.aupr_trapezoid(s, y), tool.average_precision(s, y), delta=0.05)
        T = tool.simulate_truth(rng, 10, 0.3, directed=False)
        sd, yd = tool.edge_vectors(rng.random((10, 10)), T, directed=True)
        su, yu = tool.edge_vectors(rng.random((10, 10)), T, directed=False)
        self.assertEqual((len(yd), len(yu)), (90, 45))
        self.assertEqual(int(yd.sum()), 2 * int(yu.sum()))


if __name__ == "__main__":
    unittest.main()
