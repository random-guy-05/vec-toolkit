import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("bd046_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestBoosting(unittest.TestCase):
    def test_gap_grows_with_quota_private_at_chance(self):
        for s in range(3):
            r = tool.run_demo(s, quotas=(1, 20, 300), reps=20)["by_quota"]
            self.assertLess(r["1"]["gap"], r["20"]["gap"])
            self.assertLess(r["20"]["gap"], r["300"]["gap"])
            for k in r:
                self.assertLess(abs(r[k]["private_acc"] - 0.5), 0.02)
            self.assertGreater(r["300"]["public_acc"], 0.6)

    def test_vote_beats_best_single(self):
        r = tool.run_demo(1, quotas=(300,), reps=10)["by_quota"]["300"]
        self.assertGreater(r["public_acc"], r["best_single_random_public"])


if __name__ == "__main__":
    unittest.main()
