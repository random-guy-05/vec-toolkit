import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("bd059_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestAnchors(unittest.TestCase):
    def test_anchor_points(self):
        self.assertEqual(float(tool.skill(0.6, 0.6, 0.1)), 50.0)
        self.assertEqual(float(tool.skill(0.1, 0.6, 0.1)), 100.0)
        self.assertAlmostEqual(tool.effective_weight(0.35, 0.10), 200.0)

    def test_winner_follows_steeper_metric(self):
        import numpy as np
        for s in range(6):
            r = tool.run_demo(s)
            a = r["by_anchor_set"]["A_metric1_floor_is_strong_baseline"]
            b = r["by_anchor_set"]["B_metric2_floor_is_strong_baseline"]
            self.assertAlmostEqual(a["weight_ratio_metric1_over_metric2"], 2.0)
            self.assertAlmostEqual(b["weight_ratio_metric1_over_metric2"], 0.5)
            self.assertEqual(a["winner_team"], int(np.argmin(r["raw_metric1"])))
            self.assertEqual(b["winner_team"], int(np.argmin(r["raw_metric2"])))
            self.assertTrue(r["winner_changes"])
            self.assertLess(r["kendall_tau_between_anchor_sets"][
                "A_metric1_floor_is_strong_baseline|B_metric2_floor_is_strong_baseline"], -0.5)
            c = r["by_anchor_set"]["C_same_floor_difficulty"]["totals"]
            self.assertLess(max(c) - min(c), 0.25 * (max(a["totals"]) - min(a["totals"])))

if __name__ == "__main__":
    unittest.main()
