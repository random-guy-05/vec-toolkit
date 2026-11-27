import importlib.util
import json
import pathlib
import sys
import tempfile
import unittest

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_166", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_166"] = tool
_s.loader.exec_module(tool)


class TestChainedLog(unittest.TestCase):
    def test_demo_across_seeds(self):
        for seed in (0, 7, 13):
            r = tool.demo(seed)
            self.assertTrue(r["clean"]["ok"])
            self.assertEqual(r["clean"]["records"], 12)
            self.assertEqual(r["after_crash"]["errors"], ["torn_tail(no newline)"])
            self.assertTrue(r["after_reopen"]["ok"])
            self.assertEqual(r["after_reopen"]["records"], 14)
            self.assertEqual(r["after_reopen"]["last_events"], ["recovered", "variant"])
            k = r["edited_record"]["tampered_line"]
            self.assertIn(f"{k}:hash_mismatch(edited)", r["edited_record"]["errors"])
            self.assertTrue(any(e.startswith(f"{k}:seq_gap") for e in r["deleted_record"]["errors"]))
            # rehashing the edited record moves the break to the NEXT record's prev pointer
            self.assertEqual(r["edited_and_rehashed"]["errors"], [f"{k + 1}:prev_mismatch(deleted_or_reordered)"])

    def test_reopen_continues_chain(self):
        with tempfile.TemporaryDirectory() as t:
            p = pathlib.Path(t) / "l.jsonl"
            a = tool.ChainedLog(p); a.append({"x": 1}); a.append({"x": 2})
            b = tool.ChainedLog(p); b.append({"x": 3})
            v = tool.verify(p)
            self.assertTrue(v["ok"])
            self.assertEqual([json.loads(l)["seq"] for l in p.read_text().splitlines()], [0, 1, 2])

    def test_reserved_keys(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError):
                tool.ChainedLog(pathlib.Path(t) / "l.jsonl").append({"seq": 5})


if __name__ == "__main__":
    unittest.main()
