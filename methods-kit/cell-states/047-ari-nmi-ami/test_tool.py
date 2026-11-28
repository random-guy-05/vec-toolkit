import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestIndices(unittest.TestCase):
    def test_ari_closed_form_2x2(self):
        a = np.repeat([0, 1], 10)
        b = np.array([0] * 5 + [1] * 5 + [0] * 5 + [1] * 5)
        c2 = lambda v: v * (v - 1) / 2
        s, sa, sb = 4 * c2(5), 2 * c2(10), 2 * c2(10)
        e = sa * sb / c2(20)
        self.assertAlmostEqual(tool.ari(a, b), (s - e) / ((sa + sb) / 2 - e), places=12)
        self.assertEqual(tool.ari(a, a), 1.0)
        self.assertEqual(tool.ari(a, 1 - a), 1.0)

    def test_emi_matches_permutation_average(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = rng.integers(0, 4, 60)
            y = rng.integers(0, 6, 60)
            e = tool.expected_mutual_info(tool.contingency(x, y))
            mc = np.mean([tool.mutual_info(tool.contingency(x, rng.permutation(y))) for _ in range(3000)])
            self.assertAlmostEqual(e, mc, delta=0.004)

    def test_emi_degenerate_cases(self):
        T = np.array([[5, 3], [2, 6]])
        self.assertGreater(tool.expected_mutual_info(T), 0)           # positive for finite n
        self.assertAlmostEqual(tool.expected_mutual_info(np.array([[10], [10]])), 0.0, places=12)

    def test_chance_correction_and_unadjusted_bias(self):
        rng = np.random.default_rng(0)
        truth = np.repeat(np.arange(5), 40)
        nm, ar, am = {}, {}, {}
        for c in (2, 10, 40, 80):
            r = [rng.integers(0, c, 200) for _ in range(20)]
            nm[c] = np.mean([tool.nmi(truth, x) for x in r])
            ar[c] = np.mean([tool.ari(truth, x) for x in r])
            am[c] = np.mean([tool.ami(truth, x) for x in r])
        self.assertTrue(nm[2] < nm[10] < nm[40] < nm[80])
        self.assertGreater(nm[80], 0.25)
        for c in nm:
            self.assertLess(abs(ar[c]), 0.01)
            self.assertLess(abs(am[c]), 0.02)

    def test_identical_symmetric_and_name_invariant(self):
        rng = np.random.default_rng(3)
        x = rng.integers(0, 5, 100)
        y = np.where(rng.random(100) < 0.3, rng.integers(0, 5, 100), x)
        for f in (tool.ari, tool.nmi, tool.ami):
            self.assertAlmostEqual(f(x, x), 1.0, places=10)
            self.assertAlmostEqual(f(x, y), f(y, x), places=10)
            self.assertAlmostEqual(f(x, y), f(x, (y + 7) * 3), places=10)
            self.assertLess(f(x, y), 1.0)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertAlmostEqual(out["structured_disagreements"]["identical"]["AMI"], 1.0)


class DegeneratePartitions(unittest.TestCase):
    def test_same_partition_with_each_cell_in_its_own_cluster(self):
        for size in (1, 3, 6, 30):
            labels = np.arange(size)
            reverse = labels[::-1]
            for metric in (tool.ari, tool.nmi, tool.ami, tool.rand_index):
                self.assertAlmostEqual(metric(labels, reverse), 1)

    def test_rejects_unaligned_label_vectors(self):
        with self.assertRaises(ValueError):
            tool.ami([1], [1, 2])


if __name__ == "__main__":
    unittest.main()
