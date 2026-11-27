import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestNames(unittest.TestCase):
    def test_levenshtein(self):
        self.assertEqual(tool.levenshtein("kitten", "sitting"), 3)
        self.assertEqual(tool.levenshtein("", "abc"), 3)
        self.assertEqual(tool.levenshtein("same", "same"), 0)

    def test_template_and_counter(self):
        self.assertEqual(tool.template("Kestrel_run_12"), "kestrel-run-#")
        self.assertEqual(tool.template("Kestrel-run-7"), "kestrel-run-#")
        self.assertEqual(tool.counter("v2_run13"), 13)
        self.assertIsNone(tool.counter("final"))

    def test_interleave_vs_restart(self):
        inter = [("A", 1, "x-3"), ("B", 2, "x-4"), ("C", 3, "x-5"), ("A", 4, "x-6")]
        restart = [("A", 1, "x-1"), ("B", 2, "x-1"), ("A", 3, "x-2"), ("B", 4, "x-2")]
        a, b = tool.counter_interleave(inter), tool.counter_interleave(restart)
        self.assertEqual(a["step1_frac"], 1.0)
        self.assertEqual(a["switch_frac"], 1.0)
        self.assertEqual(a["dup_frac"], 0.0)
        self.assertEqual(b["dup_frac"], 1.0)

    def test_two_rows_not_enough(self):
        groups, _ = tool.analyse([("A", 1, "ot-v1"), ("B", 2, "ot-v2")])
        self.assertFalse(groups[0]["shared_counter"])

    def test_planted_group_only(self):
        for seed in (1, 2, 3, 4, 7):
            out = tool.run(seed)
            self.assertEqual(out["shared_counter_groups"], [["K1", "K2", "K3"]])
            generic = [g for g in out["multi_account_template_groups"] if not g["shared_counter"]]
            for g in generic:
                self.assertFalse(set(g["accounts"]) & {"K1", "K2", "K3"})


if __name__ == "__main__":
    unittest.main()
