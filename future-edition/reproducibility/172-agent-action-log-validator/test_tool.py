import importlib.util
import pathlib
import sys
import unittest

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_172", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_172"] = tool
_s.loader.exec_module(tool)

EXPECT = {
    "dropped_tool_result": {"call_without_result"},
    "human_edit_then_final": set(),
    "read_hash_mismatch": {"read_hash_differs_from_last_write"},
    "clock_backwards": {"time_goes_backwards"},
    "undeclared_input_read": {"read_of_undeclared_file"},
    "edited_prompt": {"prompt_not_locked_version"},
}


class TestAuditLog(unittest.TestCase):
    def test_each_mutation_gives_exactly_its_error(self):
        for seed in (0, 7, 12, 30):
            r = tool.demo(seed)
            self.assertTrue(r["clean"]["ok"], seed)
            for name, codes in EXPECT.items():
                self.assertEqual(set(r[name]["errors"]), codes, (seed, name))
            self.assertEqual(r["human_edit_then_final"]["disclosures"], ["human_file_write"])
            self.assertTrue(r["human_edit_then_final"]["ok"])  # valid log, but must be disclosed

    def test_structural_errors(self):
        ev, psha, inputs = tool.synthetic_log(3)
        self.assertEqual({e["code"] for e in tool.validate(ev[1:], psha, inputs)["errors"]} >= {"first_event_not_prompt", "seq_not_contiguous"}, True)
        bad = [dict(e) for e in ev]; bad[2]["kind"] = "teleport"
        self.assertIn("unknown_kind", {e["code"] for e in tool.validate(bad, psha, inputs)["errors"]})
        no_final = [e for e in ev if e["kind"] != "final_artifact"]
        self.assertIn("no_final_artifact", {e["code"] for e in tool.validate(no_final, psha, inputs)["errors"]})
        bad = [dict(e) for e in ev]; bad[1]["seq"] = True   # bool is not an int here
        self.assertIn("bad_field", {e["code"] for e in tool.validate(bad, psha, inputs)["errors"]})


if __name__ == "__main__":
    unittest.main()
