import gzip
import importlib.util
import io
import pathlib
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_174", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_174"] = tool
_s.loader.exec_module(tool)


class TestArchives(unittest.TestCase):
    def test_demo_across_seeds(self):
        for seed in (0, 7, 9):
            r = tool.demo(seed)
            self.assertFalse(r["npz"]["np.savez_same_bytes_key_order_changed"])
            self.assertFalse(r["npz"]["np.savez_same_bytes_linux_vs_windows"])
            self.assertTrue(r["npz"]["deterministic_same_bytes_key_order_changed"])
            self.assertTrue(r["npz"]["deterministic_same_bytes_linux_vs_windows"])
            self.assertTrue(r["npz"]["deterministic_loads_with_np.load"])
            self.assertFalse(r["gzip"]["gzip.compress_same_bytes_one_hour_later"])
            self.assertTrue(r["gzip"]["deterministic_same_bytes"])
            self.assertFalse(r["tar"]["naive_same_bytes_after_touch"])
            self.assertTrue(r["tar"]["deterministic_same_bytes"])
            self.assertTrue(r["tar"]["deterministic_metadata_zeroed"])

    def test_deterministic_npz_independent_of_clock_and_compression_roundtrip(self):
        rng = np.random.default_rng(1)
        arrays = {"b": rng.random((4, 3)), "a": rng.integers(0, 9, 7)}
        with tempfile.TemporaryDirectory() as t:
            outs = []
            for i, ts in enumerate((1.0e9, 1.6e9)):
                p = pathlib.Path(t) / f"x{i}.npz"
                with mock.patch("time.time", return_value=ts):
                    tool.deterministic_npz(p, arrays, compress=True)
                outs.append(p.read_bytes())
                with np.load(p) as z:
                    for k in arrays:
                        self.assertTrue(np.array_equal(z[k], arrays[k]))
            self.assertEqual(outs[0], outs[1])

    def test_gzip_header_fields(self):
        g = tool.deterministic_gzip(b"abc")
        self.assertEqual(g[4:8], b"\x00\x00\x00\x00")     # MTIME field
        self.assertEqual(g[3] & 0x08, 0)                   # FNAME flag not set
        self.assertEqual(gzip.decompress(g), b"abc")

    def test_tar_roundtrip(self):
        with tempfile.TemporaryDirectory() as t:
            p = pathlib.Path(t) / "x.tar"
            tool.deterministic_tar(p, {"b.txt": b"2", "a.txt": b"1"})
            with tarfile.open(p) as tf:
                self.assertEqual(tf.getnames(), ["a.txt", "b.txt"])
                self.assertEqual(tf.extractfile("b.txt").read(), b"2")


if __name__ == "__main__":
    unittest.main()
