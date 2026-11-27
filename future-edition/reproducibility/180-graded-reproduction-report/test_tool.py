import importlib.util
import pathlib
import sys
import tempfile
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_180", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_180"] = tool
_s.loader.exec_module(tool)


class TestGradedReport(unittest.TestCase):
    def test_demo_levels_across_seeds(self):
        for seed in (0, 7, 33):
            r = tool.demo(seed)["rebuilds"]
            self.assertEqual(r["same_code"]["verdict"], "byte_identical")
            self.assertEqual(r["npz_member_order_changed"]["verdict"], "value_identical")
            self.assertEqual(r["float_accumulation_order_changed"]["verdict"], "within_tolerance")
            self.assertEqual(r["different_seed"]["verdict"], "not_reproduced")
            self.assertEqual(tool.demo(seed)["float_change_with_zero_tolerance"], "not_reproduced")

    def test_verdict_is_worst_file_and_edge_cases(self):
        rng = np.random.default_rng(2)
        a = rng.random((5, 4))
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            for d in ("ref", "new"):
                (t / d).mkdir()
            np.save(t / "ref/a.npy", a); np.save(t / "new/a.npy", a)
            np.save(t / "ref/b.npy", a); np.save(t / "new/b.npy", a.astype(np.float32))   # dtype change
            (t / "ref/c.txt").write_text("x"); (t / "new/c.txt").write_text("y")
            np.save(t / "new/extra.npy", a)
            r = tool.compare_bundles(t / "ref", t / "new")
            self.assertEqual(r["files"]["a.npy"]["level"], "byte_identical")
            self.assertEqual(r["files"]["b.npy"]["level"], "not_reproduced")
            self.assertEqual(r["files"]["c.txt"]["level"], "not_reproduced")
            self.assertEqual(r["extra_files_in_rebuild"], ["extra.npy"])
            self.assertEqual(r["verdict"], "not_reproduced")
            (t / "new/b.npy").unlink()
            self.assertEqual(tool.compare_bundles(t / "ref", t / "new")["files"]["b.npy"]["evidence"]["reason"],
                             "missing in rebuild")

    def test_tolerance_boundary(self):
        a = np.linspace(1, 2, 50)
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            (t / "r").mkdir(); (t / "n").mkdir()
            np.save(t / "r/x.npy", a)
            np.save(t / "n/x.npy", a * (1 + 5e-7))
            self.assertEqual(tool.compare_bundles(t / "r", t / "n", rtol=1e-6)["verdict"], "within_tolerance")
            self.assertEqual(tool.compare_bundles(t / "r", t / "n", rtol=1e-7)["verdict"], "not_reproduced")

    def test_nan_and_overflow_evidence_still_serialises(self):
        import json
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            (t / "r").mkdir(); (t / "n").mkdir()
            np.save(t / "r/x.npy", np.array([np.nan, 0.0]))
            np.save(t / "n/x.npy", np.array([1.0, 1e300]))   # NaN vs number; relative diff overflows
            r = tool.compare_bundles(t / "r", t / "n")
            json.dumps(r, allow_nan=False)
            self.assertEqual(r["verdict"], "not_reproduced")
            np.save(t / "r/y.npy", np.array([np.nan, np.nan]))
            np.save(t / "n/y.npy", np.array([1.0, 2.0]))
            json.dumps(tool.compare_bundles(t / "r", t / "n"), allow_nan=False)

    def test_markdown_has_one_row_per_file(self):
        rep = {"verdict": "byte_identical", "tolerance": {"rtol": 0, "atol": 0}, "extra_files_in_rebuild": [],
               "files": {"a": {"level": "byte_identical", "evidence": {"sha256": "x"}},
                         "b": {"level": "byte_identical", "evidence": {"sha256": "y"}}}}
        md = tool.to_markdown(rep)
        self.assertEqual(sum(l.startswith("| `") for l in md.splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
