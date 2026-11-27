import importlib.util
import pathlib
import sys
import tempfile
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_176", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_176"] = tool
_s.loader.exec_module(tool)


class TestScanner(unittest.TestCase):
    def test_variants_and_false_friends(self):
        rx = tool.variant_regex("E8.25")
        for s in ("E8.25", "e8_25", "E8-25", "E8p25", "E8 25", "stage=E8.25;", "probe_E8p25.json", "(e8.25)"):
            self.assertIsNotNone(rx.search(s), s)
        for s in ("E8.5", "E18.25", "E8.250", "E8.2", "XE8.25", "E8.25a", "E8..25"):
            self.assertIsNone(rx.search(s), s)
        rx = tool.variant_regex("SPC-0042")
        self.assertIsNotNone(rx.search("from spc_0042 slices"))
        self.assertIsNone(rx.search("SPC-00421"))

    def test_demo_finds_every_planted_leak_and_nothing_else(self):
        for seed in (0, 7, 77):
            r = tool.demo(seed)
            self.assertEqual(len(r["planted_found"]), r["planted_leaks"], seed)
            self.assertEqual(r["unexpected_locations"], [])
            self.assertEqual(r["false_friend_controls_matched"], [])

    def test_object_arrays_flagged_not_loaded(self):
        with tempfile.TemporaryDirectory() as t:
            np.save(pathlib.Path(t) / "obj.npy", np.array(["E8.25", None], dtype=object), allow_pickle=True)
            f = tool.scan_tree(t, {"stage": ["E8.25"]})
            self.assertEqual([x["category"] for x in f], ["unscannable"])

    def test_clean_tree_has_no_findings(self):
        with tempfile.TemporaryDirectory() as t:
            (pathlib.Path(t) / "a.py").write_text("STAGES = ['E7.5', 'E8.0']\n")
            np.savez(pathlib.Path(t) / "s.npz", names=np.array(["E8.5", "E9.25"]))
            self.assertEqual(tool.scan_tree(t, {"stage": ["E8.25"]}), [])


if __name__ == "__main__":
    unittest.main()
