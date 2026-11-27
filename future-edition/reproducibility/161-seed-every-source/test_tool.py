import importlib.util
import pathlib
import sys
import tempfile
import unittest

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_161", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_161"] = tool
_s.loader.exec_module(tool)


class TestSeedSources(unittest.TestCase):
    def test_sorted_and_seeded_variants_reproduce_across_hash_seeds(self):
        for seed in (1, 7, 23):
            res = tool.demo(seed, n_runs=3)
            t = res["across_hash_seeds"]
            for key in ("sorted_iteration", "ranked_with_tiebreak", "numpy_seeded"):
                self.assertTrue(t[key]["reproducible"], (seed, key))
            # 40 distinct strings: identical set order under 3 hash seeds is
            # astronomically unlikely.
            self.assertFalse(t["set_iteration"]["reproducible"], seed)
            self.assertFalse(t["ranked_from_set"]["reproducible"], seed)
            self.assertFalse(t["numpy_unseeded"]["reproducible"], seed)

    def test_fixed_hash_seed_makes_set_order_repeat(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = tool.run_child(5, 123, tmp)
            b = tool.run_child(5, 123, tmp)
        self.assertEqual(a["set_iteration"], b["set_iteration"])
        self.assertEqual(a["ranked_from_set"], b["ranked_from_set"])
        self.assertNotEqual(a["numpy_unseeded"], b["numpy_unseeded"])

    def test_seed_everything_repeats_in_process(self):
        import random
        g1 = tool.seed_everything(11); r1 = (random.random(), g1.random())
        g2 = tool.seed_everything(11); r2 = (random.random(), g2.random())
        self.assertEqual(r1, r2)


if __name__ == "__main__":
    unittest.main()
