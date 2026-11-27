import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("bd060_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestAggregation(unittest.TestCase):
    def setUp(self):
        self.runs = [tool.run_demo(s, reps=80)["by_aggregator"] for s in range(4)]

    def test_sum_compensates_others_prefer_balance(self):
        for r in self.runs:
            self.assertAlmostEqual(r["sum"]["balanced_minus_specialist"], 0.0, places=9)
            for k in ("median", "minimum", "geometric_mean_excess", "trimmed_mean_1"):
                self.assertGreater(r[k]["balanced_minus_specialist"], 0)

    def test_hack_moves_sum_more_than_median(self):
        for r in self.runs:
            jump = lambda k: r[k]["hacker_rank_before"] - r[k]["hacker_rank_after_one_metric_100"]
            self.assertGreater(jump("sum"), 0)
            self.assertLessEqual(jump("median"), jump("sum"))

    def test_efficiency_cost(self):
        for r in self.runs:
            self.assertGreater(r["sum"]["honest_rank_tau"], r["minimum"]["honest_rank_tau"])
            self.assertGreater(r["sum"]["honest_rank_tau"], r["median"]["honest_rank_tau"])


if __name__ == "__main__":
    unittest.main()
