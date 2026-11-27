import importlib.util
import json
import pathlib
import sys
import unittest

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_162", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_162"] = tool
_s.loader.exec_module(tool)


class TestFingerprint(unittest.TestCase):
    def test_fingerprint_is_json_and_non_identifying(self):
        fp = tool.collect_fingerprint()
        text = json.dumps(fp)
        import socket, os
        try:
            host = socket.gethostname()
        except Exception:
            host = ""
        if host:
            self.assertNotIn(host, text)
        self.assertNotIn(os.getcwd(), text)
        self.assertIn("numpy.version", fp)

    def test_digest_is_key_order_invariant(self):
        fp = tool.collect_fingerprint()
        rev = dict(reversed(list(fp.items())))
        self.assertEqual(tool.digest(fp), tool.digest(rev))

    def test_probe_repeatable_and_seed_sensitive(self):
        for seed in (0, 3, 7):
            self.assertEqual(tool.numeric_probe(seed)["digest"], tool.numeric_probe(seed)["digest"])
            self.assertNotEqual(tool.numeric_probe(seed)["digest"], tool.numeric_probe(seed + 1)["digest"])

    def test_compare_verdict_is_worst_class(self):
        base = tool.collect_fingerprint()
        self.assertEqual(tool.compare(base, dict(base))["verdict"], "identical")
        o = dict(base); o["cpu_count"] = base["cpu_count"] + 1
        self.assertEqual(tool.compare(base, o)["verdict"], "benign_differences")
        o["numpy.blas"] = "x"
        self.assertEqual(tool.compare(base, o)["verdict"], "floats_may_change")
        o["numpy.version"] = "0.0"
        self.assertEqual(tool.compare(base, o)["verdict"], "bytes_may_change")

    def test_demo_deterministic(self):
        for seed in (1, 7):
            self.assertEqual(tool.demo(seed), tool.demo(seed))


if __name__ == "__main__":
    unittest.main()
