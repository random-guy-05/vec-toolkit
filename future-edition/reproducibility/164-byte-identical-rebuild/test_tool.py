import importlib.util
import pathlib
import sys
import tempfile
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_164", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_164"] = tool
_s.loader.exec_module(tool)


class TestRebuild(unittest.TestCase):
    def test_first_difference_exact_offset(self):
        rng = np.random.default_rng(0)
        for _ in range(20):
            a = rng.integers(0, 256, 500, dtype=np.uint8).tobytes()
            off = int(rng.integers(0, 500))
            b = bytearray(a); b[off] ^= 0xFF
            d = tool.first_difference(a, bytes(b))
            self.assertEqual(d["first_offset"], off)
            self.assertEqual(d["differing_bytes_in_common_prefix"], 1)
        self.assertTrue(tool.first_difference(b"abc", b"abc")["identical"])
        self.assertEqual(tool.first_difference(b"abc", b"abcd")["first_offset"], 3)

    def test_builders_across_seeds(self):
        for seed in (1, 7, 42):
            r = tool.demo(seed)["builders"]
            self.assertTrue(r["clean"]["identical"])
            self.assertFalse(r["timestamp_and_order"]["identical"])
            self.assertIn("pred.npy", r["timestamp_and_order"]["matching_files"])
            self.assertEqual(set(r["timestamp_and_order"]["differing_files"]), {"genes.txt", "report.json"})
            self.assertEqual(set(r["forgotten_seed"]["differing_files"]), {"pred.npy"})
            # .npy header is 128 bytes in format 1.0, so a data change starts after it
            self.assertGreaterEqual(r["forgotten_seed"]["differing_files"]["pred.npy"]["first_offset"], 128)

    def test_missing_and_extra(self):
        with tempfile.TemporaryDirectory() as t:
            a = pathlib.Path(t) / "a"; b = pathlib.Path(t) / "b"
            a.mkdir(); b.mkdir()
            (a / "x").write_text("1"); (a / "y").write_text("2")
            (b / "x").write_text("1"); (b / "z").write_text("3")
            c = tool.compare_trees(a, b)
            self.assertEqual(c["missing_in_rebuild"], ["y"])
            self.assertEqual(c["extra_in_rebuild"], ["z"])
            self.assertFalse(c["identical"])


if __name__ == "__main__":
    unittest.main()
