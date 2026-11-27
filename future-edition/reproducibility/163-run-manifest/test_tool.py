import hashlib
import importlib.util
import pathlib
import sys
import tempfile
import unittest

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_163", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_163"] = tool
_s.loader.exec_module(tool)


class TestManifest(unittest.TestCase):
    def test_sha256_matches_hashlib_on_multichunk_file(self):
        with tempfile.TemporaryDirectory() as t:
            p = pathlib.Path(t) / "x.bin"
            data = bytes(range(256)) * 9000  # > 1 chunk
            p.write_bytes(data)
            self.assertEqual(tool.sha256_file(p), hashlib.sha256(data).hexdigest())

    def test_demo_mechanism_across_seeds(self):
        for seed in (0, 7, 19):
            r = tool.demo(seed)
            self.assertTrue(r["clean_verify"]["ok"])
            self.assertTrue(r["digest_ignores_volatile_section"])
            self.assertTrue(r["paths_relative"])
            f = r["after_tamper"]["files"]
            self.assertEqual(f["input:inputs/labels.npy"], "modified")
            self.assertEqual(f["input:inputs/counts.npy"], "ok")
            self.assertEqual(f["output:outputs/summary.json"], "missing")
            self.assertEqual(r["after_tamper"]["undeclared_outputs"], ["outputs/scratch_debug.npy"])
            self.assertTrue(r["edited_params_detected"])

    def test_manifest_independent_of_listing_order(self):
        with tempfile.TemporaryDirectory() as t:
            root = pathlib.Path(t)
            for n in "abc":
                (root / n).write_text(n)
            m1 = tool.build_manifest(root, ["a", "b"], ["c"], {"x": 1, "y": 2}, ["cmd"])
            m2 = tool.build_manifest(root, ["b", "a"], ["c"], {"y": 2, "x": 1}, ["cmd"])
            self.assertEqual(m1["manifest_sha256"], m2["manifest_sha256"])


if __name__ == "__main__":
    unittest.main()
