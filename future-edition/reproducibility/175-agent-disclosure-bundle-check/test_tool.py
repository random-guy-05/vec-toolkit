import importlib.util
import pathlib
import sys
import tempfile
import unittest

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_175", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_175"] = tool
_s.loader.exec_module(tool)

EXPECT = {
    "prompt_edited_after_lock": ({"prompt_matches_lock"}, False),
    "undisclosed_human_edit": ({"human_interventions_match_log"}, False),
    "submission_replaced_after_manifest": ({"manifest_lists_submission_hash", "final_artifact_in_log_matches_submission"}, False),
    "external_data_without_licence": ({"external_data_licensed_and_scoped"}, False),
    "rebuild_script_drifted": ({"rebuild_script_matches_prompt_commands"}, True),  # recommended only
}


class TestBundle(unittest.TestCase):
    def test_each_defect_fails_exactly_its_checks(self):
        for seed in (0, 7, 15):
            r = tool.demo(seed)
            self.assertTrue(r["complete"]["complete"])
            self.assertEqual(r["complete"]["failed"], [])
            for name, (failed, complete) in EXPECT.items():
                self.assertEqual(set(r[name]["failed"]), failed, (seed, name))
                self.assertEqual(r[name]["complete"], complete, (seed, name))

    def test_empty_directory_fails_every_required_check(self):
        with tempfile.TemporaryDirectory() as t:
            r = tool.check_bundle(t)
            self.assertFalse(r["complete"])
            self.assertTrue(r["required_passed"].startswith("0/"))


if __name__ == "__main__":
    unittest.main()
