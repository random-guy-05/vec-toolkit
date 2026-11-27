import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("bd051_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestRepeats(unittest.TestCase):
    def test_sd_shrinks_like_sqrt_k(self):
        for s in range(2):
            t = tool.run_demo(s, ms=(100,), Ks=(1, 16), reps=30)["by_setting"]
            ratio = t["m=100,K=1"]["score_sd"] / t["m=100,K=16"]["score_sd"]
            self.assertGreater(ratio, 2.2)
            self.assertLess(ratio, 7.0)

    def test_common_truth_reduces_difference_sd(self):
        for s in range(2):
            t = tool.run_demo(s, ms=(100,), Ks=(1,), reps=40)["by_setting"]["m=100,K=1"]
            self.assertLess(t["diff_sd_common_truth"], t["diff_sd_independent_truth"])

    def test_more_cells_less_noise(self):
        t = tool.run_demo(3, ms=(100, 300), Ks=(1,), reps=30)["by_setting"]
        self.assertLess(t["m=300,K=1"]["score_sd"], t["m=100,K=1"]["score_sd"])


if __name__ == "__main__":
    unittest.main()
