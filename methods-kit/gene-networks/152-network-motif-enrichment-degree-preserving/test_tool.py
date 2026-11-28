import importlib.util
import itertools
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def brute_counts(A):
    n = len(A)
    ffl = cyc = 0
    for i, j, k in itertools.permutations(range(n), 3):
        ffl += A[i, j] and A[j, k] and A[i, k]
        cyc += A[i, j] and A[j, k] and A[k, i]
    mutual = sum(A[i, j] and A[j, i] for i, j in itertools.combinations(range(n), 2))
    return {"ffl": int(ffl), "cycle3": int(cyc // 3), "mutual": int(mutual)}


class TestMotifEnrichment(unittest.TestCase):
    def test_counts_match_brute_force(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            A = tool.erdos_renyi(12, int(rng.integers(15, 50)), rng)
            self.assertEqual(tool.motif_counts(A), brute_counts(A))

    def test_shuffle_preserves_degrees_and_simplicity(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            A = tool.hub_network(40, 160, rng)
            B = tool.degree_preserving_shuffle(A, rng)
            self.assertTrue(np.array_equal(A.sum(0), B.sum(0)))
            self.assertTrue(np.array_equal(A.sum(1), B.sum(1)))
            self.assertEqual(int(np.trace(B)), 0)
            self.assertTrue(set(np.unique(B)) <= {0, 1})
            self.assertLess((A * B).sum() / A.sum(), 0.5)        # the swaps actually mix

    def test_planted_ffls_are_enriched(self):
        zs = []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            A = tool.planted_ffl_network(50, 100, 45, rng)
            z = tool.enrichment(A, rng, 60, "degree")
            zs.append(z["ffl"]["z"])
            self.assertGreater(z["ffl"]["z"], 1.5)
            self.assertLess(abs(z["cycle3"]["z"]), 3.0)        # the pattern that was not planted
        self.assertGreater(np.mean(zs), 2.5)

    def test_random_graph_is_not_enriched_on_average(self):
        zs = []
        for seed in range(8):
            rng = np.random.default_rng(50 + seed)
            A = tool.erdos_renyi(40, 160, rng)
            zs.append(tool.enrichment(A, rng, 40, "degree")["ffl"]["z"])
        self.assertLess(abs(np.mean(zs)), 1.0)
        self.assertLess(max(abs(np.array(zs))), 3.5)

    def test_hubs_fool_the_erdos_renyi_null_but_not_the_degree_null(self):
        for seed in range(3):
            rng = np.random.default_rng(100 + seed)
            A = tool.hub_network(50, 200, rng)
            z_er = tool.enrichment(A, rng, 40, "er")["ffl"]["z"]
            z_deg = tool.enrichment(A, rng, 40, "degree")["ffl"]["z"]
            self.assertGreater(z_er, 10.0)
            self.assertLess(z_deg, 3.0)


if __name__ == "__main__":
    unittest.main()
