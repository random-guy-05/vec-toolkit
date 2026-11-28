import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestLabelTransfer(unittest.TestCase):
    def test_vote_matches_brute_force(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            Xr, yr, Xq, _ = tool.make_task(rng, 30, 10, 6)
            lab, conf, dk = tool.knn_vote(Xr, yr, Xq, 7)
            for i in range(len(Xq)):
                d = np.linalg.norm(Xr - Xq[i], axis=1)
                nn = np.argsort(d, kind="stable")[:7]
                w = 1 / (d[nn] + 1e-9)
                v = {t: w[yr[nn] == t].sum() for t in np.unique(yr)}
                best = max(v, key=v.get)
                self.assertEqual(lab[i], best)
                self.assertAlmostEqual(conf[i], v[best] / sum(v.values()), places=10)
                self.assertAlmostEqual(dk[i], d[nn].mean(), places=10)

    def test_k1_has_full_confidence_and_reference_self_match(self):
        Xr, yr, Xq, _ = tool.make_task(np.random.default_rng(0), 30, 10, 6)
        lab, conf, _ = tool.knn_vote(Xr, yr, Xq, 1)
        self.assertTrue(np.allclose(conf, 1.0))
        lab, _, _ = tool.knn_vote(Xr, yr, Xr, 5)
        self.assertTrue(np.array_equal(lab, yr))

    def test_rejection_trades_coverage_for_accuracy(self):
        for seed in range(4):
            Xr, yr, Xq, yq = tool.make_task(np.random.default_rng(seed), 60, 40, 10, 1.6)
            known = yq >= 0
            cover, acc = [], []
            for tau in (0.0, 0.7, 0.9, 0.99):
                lab, _, _ = tool.annotate(Xr, yr, Xq, min_conf=tau)
                kept = known & (lab >= 0)
                cover.append(kept.sum())
                acc.append((lab[kept] == yq[kept]).mean())
            self.assertTrue(all(np.diff(cover) <= 0))
            self.assertGreaterEqual(acc[-1], acc[0])

    def test_novel_type_fools_vote_share_but_not_distance_cutoff(self):
        for seed in range(4):
            Xr, yr, Xq, yq = tool.make_task(np.random.default_rng(seed))
            novel, known = yq < 0, yq >= 0
            cut = tool.distance_cutoff(Xr, yr)
            by_share, _, _ = tool.annotate(Xr, yr, Xq, min_conf=0.6)
            by_dist, _, _ = tool.annotate(Xr, yr, Xq, min_conf=0.0, dist_cut=cut)
            self.assertLess((by_share[novel] < 0).mean(), 0.3)
            self.assertGreater((by_dist[novel] < 0).mean(), 0.95)
            self.assertLess((by_dist[known] < 0).mean(), 0.1)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertGreater(out["rules"]["both"]["novel_cells_rejected"], 0.9)


if __name__ == "__main__":
    unittest.main()
