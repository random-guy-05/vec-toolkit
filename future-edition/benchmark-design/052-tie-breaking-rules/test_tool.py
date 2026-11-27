import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("bd052_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestTies(unittest.TestCase):
    def test_coarser_rounding_more_ties(self):
        for s in range(3):
            r = tool.run_demo(s, decimals=(0, 1, 2), boards=1500)["by_rounding"]
            p = [r[f"decimals={d}"]["p_tie_at_prize_line"] for d in (0, 1, 2)]
            self.assertGreater(p[0], p[1])
            self.assertGreater(p[1], p[2])

    def test_rule_quality(self):
        for s in range(3):
            r = tool.run_demo(s, decimals=(0,), boards=3000)["by_rounding"]["decimals=0"]["p_rule_picks_truly_better"]
            self.assertLess(abs(r["earliest_timestamp"] - 0.5), 0.1)
            self.assertGreater(r["secondary_metric"], r["earliest_timestamp"])
            self.assertGreater(r["unrounded_score"], 0.5)


if __name__ == "__main__":
    unittest.main()
