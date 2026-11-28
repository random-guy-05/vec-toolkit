import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("spatial_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _tissue(rng, n=500, P=6, r=0.08):
    xy = rng.random((n, 2))
    types = rng.integers(0, 3, n)
    L, R = rng.lognormal(0, 0.5, (n, P)), rng.lognormal(0, 0.5, (n, P))
    src, dst = tool.radius_edges(xy, r)
    return xy, types, L, R, src, dst


class TestContactScores(unittest.TestCase):
    def test_radius_edges_match_brute_force_and_are_symmetric(self):
        rng = np.random.default_rng(0)
        xy = rng.random((200, 2))
        s, d = tool.radius_edges(xy, 0.1, chunk=37)
        D = np.sqrt(((xy[:, None] - xy[None]) ** 2).sum(2))
        np.fill_diagonal(D, np.inf)
        i, j = np.nonzero(D <= 0.1)
        self.assertEqual(set(zip(s, d)), set(zip(i, j)))
        self.assertEqual(set(zip(s, d)), set(zip(d, s)))

    def test_scores_match_explicit_loop(self):
        rng = np.random.default_rng(1)
        xy, types, L, R, src, dst = _tissue(rng, 150, 3, 0.15)
        sc, cnt = tool.contact_scores(L, R, types, src, dst, 3)
        for a in range(3):
            for b in range(3):
                m = [(i, j) for i, j in zip(src, dst) if types[i] == a and types[j] == b]
                self.assertEqual(int(cnt[a, b]), len(m))
                if m:
                    self.assertAlmostEqual(sc[a, b, 1], np.mean([L[i, 1] * R[j, 1] for i, j in m]), places=10)

    def test_expected_sum_under_label_permutation_has_closed_form(self):
        rng = np.random.default_rng(2)
        xy, types, L, R, src, dst = _tissue(rng, 300, 2, 0.1)
        n = len(types)
        n_a = np.bincount(types, minlength=3).astype(float)
        total = (L[src] * R[dst]).sum(0)
        acc = np.zeros((3, 3, 2))
        reps = 1500
        for _ in range(reps):
            acc += tool.contact_scores(L, R, rng.permutation(types), src, dst, 3, stat="sum")[0]
        acc /= reps
        for a in range(3):
            for b in range(3):
                pair = n_a[a] * (n_a[b] - (a == b)) / (n * (n - 1))
                self.assertTrue(np.allclose(acc[a, b], pair * total, rtol=0.05), (a, b, acc[a, b], pair * total))

    def test_null_p_values_are_uniform_and_respect_floor(self):
        rates, floor = [], 1.0
        for seed in range(4):
            rng = np.random.default_rng(seed)
            xy, types, L, R, src, dst = _tissue(rng, 400, 8, 0.09)
            _, p = tool.permutation_pvalues(L, R, types, src, dst, 3, 99, rng)
            rates.append(np.mean(p < 0.05))
            floor = min(floor, p.min())
            self.assertAlmostEqual(float(p.mean()), 0.5, delta=0.08)
        self.assertLessEqual(np.mean(rates), 0.09)
        self.assertGreaterEqual(floor, 1 / 100 - 1e-12)

    def test_planted_contact_pair_found_and_distant_pair_not_by_contact(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            n = 1200
            xy = rng.random((n, 2))
            types = np.minimum((xy[:, 0] * 4).astype(int), 3)
            L, R = rng.lognormal(0, 0.5, (n, 2)), rng.lognormal(0, 0.5, (n, 2))
            L[types == 0, 0] *= 4
            R[types == 1, 0] *= 4
            L[types == 0, 1] *= 4
            R[types == 3, 1] *= 4
            src, dst = tool.radius_edges(xy, 0.05)
            obs, pc = tool.permutation_pvalues(L, R, types, src, dst, 4, 99, rng)
            _, pe = tool.permutation_pvalues(L, R, types, src, dst, 4, 99, rng, contact=False)
            self.assertLessEqual(pc[0, 1, 0], 0.02)
            self.assertLessEqual(pe[0, 1, 0], 0.02)
            self.assertEqual(float(tool.contact_scores(L, R, types, src, dst, 4)[1][0, 3]), 0.0)   # no contacts 0 -> 3
            self.assertLessEqual(pe[0, 3, 1], 0.02)               # expression alone cannot tell
            self.assertGreater(pc[0, 3, 1], 0.5)                  # contact scoring does

    def test_bad_stat(self):
        rng = np.random.default_rng(0)
        xy, types, L, R, src, dst = _tissue(rng, 50, 2, 0.2)
        with self.assertRaises(ValueError):
            tool.contact_scores(L, R, types, src, dst, 3, stat="max")


if __name__ == "__main__":
    unittest.main()
