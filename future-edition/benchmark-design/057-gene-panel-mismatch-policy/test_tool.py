import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("bd057_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestPanel(unittest.TestCase):
    def test_drop_policy_rewards_pruning(self):
        for s in range(5):
            p = tool.run_demo(s)["policies"]
            self.assertGreater(p["drop"]["gain_from_median_pruning"], 2.0)
            self.assertLess(p["floor_fill"]["gain_from_median_pruning"], p["drop"]["gain_from_median_pruning"])
            self.assertLess(p["zero_fill"]["gain_from_median_pruning"], 0)
            # under floor_fill, dropping only genes worse than the floor equals submitting the floor baseline
            self.assertGreaterEqual(p["floor_fill"]["drop_below_own_floor"], p["floor_fill"]["full_panel"] - 1.0)

    def test_policies_agree_on_full_panel(self):
        for s in range(3):
            p = tool.run_demo(s)["policies"]
            self.assertAlmostEqual(p["drop"]["full_panel"], p["floor_fill"]["full_panel"], places=9)
            self.assertAlmostEqual(p["drop"]["full_panel"], p["zero_fill"]["full_panel"], places=9)

    def test_position_matching_breaks(self):
        for s in range(3):
            m = tool.run_demo(s)["column_matching_on_shuffled_file"]
            self.assertGreater(m["by_name"], m["by_position"] + 20)

    def test_floor_fill_missing_is_50(self):
        rng = np.random.default_rng(0)
        names, truth, pred, f, c = tool.make_world(rng, G=5)
        self.assertEqual(tool.panel_score(pred[:, :0], [], truth, names, f, c, "floor_fill"), 50.0)


if __name__ == "__main__":
    unittest.main()
