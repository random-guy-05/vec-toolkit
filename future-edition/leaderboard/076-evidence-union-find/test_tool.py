import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


def bfs_components(nodes, edges):
    adj = {n: set() for n in nodes}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    seen, comps = set(), []
    for n in nodes:
        if n in seen:
            continue
        stack, comp = [n], []
        seen.add(n)
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in adj[x] - seen:
                seen.add(y)
                stack.append(y)
        comps.append(sorted(comp))
    return sorted(comps, key=lambda v: (-len(v), v))


class TestUnionFind(unittest.TestCase):
    def test_matches_bfs(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            nodes = list(range(30))
            edges = [tuple(rng.choice(30, 2, replace=False)) for _ in range(20)]
            uf = tool.UnionFind(nodes)
            for a, b in edges:
                uf.union(a, b)
            self.assertEqual(uf.groups(), bfs_components(nodes, edges))

    def test_refinement_with_threshold(self):
        for seed in (1, 2, 3):
            sweep = tool.run(seed)["sweep"]
            for lo, hi in zip(sweep, sweep[1:]):
                for g in hi["clusters"]:
                    self.assertTrue(any(set(g) <= set(h) for h in lo["clusters"]))

    def test_planted_recovered_and_chain(self):
        for seed in (4, 5, 6, 7):
            out = tool.run(seed)
            members = [c["members"] for c in out["clusters"]]
            self.assertIn(["A1", "A2", "A3"], members)
            self.assertIn(["B1", "B2"], members)
            self.assertNotIn(["C1", "C2"], members)
            a = [c for c in out["clusters"] if c["members"] == ["A1", "A2", "A3"]][0]
            self.assertTrue(a["chained"])
            self.assertAlmostEqual(a["direct_pair_share"], 2 / 3, places=3)
            self.assertEqual(len(out["clusters"]), 2)

    def test_external_edge_adds(self):
        acct, vals, ext = tool.make_board(8)
        ev = tool.account_evidence(acct, vals, ext)
        self.assertGreaterEqual(ev[("C1", "C2")], 12.0)
        self.assertIn(["C1", "C2"], tool.cluster(sorted(set(acct)), ev, 10.0))


if __name__ == "__main__":
    unittest.main()
