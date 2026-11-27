import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("bd047_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestSplit(unittest.TestCase):
    def test_tradeoff_directions(self):
        for s in range(3):
            t = tool.run_demo(s, reps=15, fracs=(0.1, 0.9))["by_public_fraction"]
            lo, hi = t["0.1"], t["0.9"]
            self.assertGreater(lo["public_optimism"], hi["public_optimism"])
            self.assertGreater(lo["selection_regret"], hi["selection_regret"])
            self.assertGreater(lo["private_rank_tau"], hi["private_rank_tau"])

    def test_tau_identity(self):
        self.assertEqual(tool.kendall_tau([1, 2, 3], [1, 2, 3]), 1.0)
        self.assertEqual(tool.kendall_tau([1, 2, 3], [3, 2, 1]), -1.0)


if __name__ == "__main__":
    unittest.main()
