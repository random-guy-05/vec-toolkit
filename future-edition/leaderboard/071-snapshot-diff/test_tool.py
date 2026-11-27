import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestSnapshotDiff(unittest.TestCase):
    def test_self_diff_empty(self):
        a, _, _ = tool.make_snapshots(1)
        d = tool.diff(a, a)
        for k in ("added", "removed", "renamed", "rescored", "new_teams", "gone_teams"):
            self.assertEqual(d[k], [])
        self.assertEqual(d["rank_moves_up_positive"], {})

    def test_planted_changes_recovered(self):
        for seed in (2, 3, 4, 7):
            a, b, t = tool.make_snapshots(seed)
            d = tool.diff(a, b)
            self.assertEqual(len(d["added"]), t["added"])
            self.assertEqual(d["removed"], [list(t["removed_key"])])
            self.assertEqual([r["key"] for r in d["rescored"]], [list(t["rescored_key"])])
            self.assertEqual(list(d["rescored"][0]["changes"]), ["mmd"])
            self.assertEqual(d["renamed"][0]["from"], list(t["renamed_from"]))
            self.assertEqual(d["new_teams"], [t["new_team"]])

    def test_symmetry(self):
        for seed in (5, 6):
            a, b, _ = tool.make_snapshots(seed)
            ab, ba = tool.diff(a, b), tool.diff(b, a)
            self.assertEqual(sorted(ab["added"]), sorted(ba["removed"]))
            self.assertEqual(sorted(ab["removed"]), sorted(ba["added"]))
            self.assertEqual(ab["new_teams"], ba["gone_teams"])

    def test_rank_moves_consistent(self):
        a, b, _ = tool.make_snapshots(8)
        ra, _ = tool.best_ranks(a)
        rb, _ = tool.best_ranks(b)
        for t, m in tool.diff(a, b)["rank_moves_up_positive"].items():
            self.assertEqual(ra[t] - rb[t], m)


if __name__ == "__main__":
    unittest.main()
