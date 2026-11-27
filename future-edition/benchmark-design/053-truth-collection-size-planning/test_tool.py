import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("bd053_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestPlanning(unittest.TestCase):
    def test_specimens_beat_cells(self):
        for s in range(3):
            r = tool.run_demo(s)
            one = r["reliability_one_specimen_vs_cells"]
            fb = r["reliability_fixed_budget_vs_specimens"]
            self.assertLess(one["16000"] - one["1000"], 0.06)               # cells saturate
            self.assertGreater(fb["S=4,n=1000"] - fb["S=1,n=4000"], 0.08)   # specimens help
            self.assertGreater(fb["S=8,n=500"], fb["S=2,n=2000"])

    def test_variance_closed_form(self):
        self.assertAlmostEqual(tool.truth_mean_var(4, 100, 0.2, 1.0), 0.01 + 1 / 400)
        self.assertAlmostEqual(tool.truth_mean_var(1, 10 ** 12, 0.15, 1.0), 0.0225, places=9)


if __name__ == "__main__":
    unittest.main()
