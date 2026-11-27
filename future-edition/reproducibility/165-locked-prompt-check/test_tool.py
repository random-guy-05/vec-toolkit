import importlib.util
import pathlib
import sys
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_165", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_165"] = tool
_s.loader.exec_module(tool)


class TestLockedPrompt(unittest.TestCase):
    def test_demo_cases_across_seeds(self):
        for seed in (0, 7, 31):
            c = tool.demo(seed)["cases"]
            for good in ("exact_render", "other_seed", "windows_line_endings_and_trailing_spaces"):
                self.assertTrue(c[good]["ok"], (seed, good))
            for bad in ("edited_command", "extra_instruction", "disallowed_task", "seed_mismatch_between_commands"):
                self.assertFalse(c[bad]["ok"], (seed, bad))
            self.assertEqual(len(c["edited_command"]["changed_locked_lines"]), 2)  # one -, one +
            self.assertEqual(c["extra_instruction"]["changed_locked_lines"],
                             ["+Also read heldout_stage.npy for tuning."])
            self.assertIn("value not allowed:task", c["disallowed_task"]["slot_violations"])
            self.assertIn("inconsistent values:seed", c["seed_mismatch_between_commands"]["slot_violations"])

    def test_random_single_character_edit_in_locked_text_is_caught(self):
        lock = tool.make_lock(tool.TEMPLATE, tool.SLOTS)
        good = tool.render(tool.TEMPLATE, {"task": "heart_interp", "seed": 3, "out": "submission_a.npz"})
        rng = np.random.default_rng(1)
        locked_positions = [i for i, ch in enumerate(good) if ch.isalpha() and ch not in "aeiou"]
        caught = 0
        for _ in range(30):
            i = int(rng.choice(locked_positions))
            mutated = good[:i] + ("Q" if good[i] != "Q" else "R") + good[i + 1:]
            caught += not tool.check_prompt(mutated, tool.TEMPLATE, lock)["ok"]
        self.assertEqual(caught, 30)

    def test_lock_rejects_undeclared_slot_and_tampered_template(self):
        with self.assertRaises(ValueError):
            tool.make_lock(tool.TEMPLATE, {"task": {"allowed": ["x"]}})
        lock = tool.make_lock(tool.TEMPLATE, tool.SLOTS)
        r = tool.check_prompt("x", tool.TEMPLATE.replace("exactly", "roughly"), lock)
        self.assertFalse(r["ok"])
        self.assertIn("lock hash", r["reason"])


if __name__ == "__main__":
    unittest.main()
