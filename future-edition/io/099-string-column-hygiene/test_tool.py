import importlib.util
import pathlib
import unicodedata
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_099_tool", _p)
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 33)


class TestStrings(unittest.TestCase):
    def test_every_injected_issue_audited_and_cleaned(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            names = T.make_names(rng)
            bad, where = T.corrupt(rng, names)
            aud = T.audit_strings(bad)
            for kind, i in where.items():
                self.assertIn(i, aud.get(kind, []), (s, kind))
            self.assertEqual([T.clean_string(b) for b in bad], names)

    def test_clean_names_produce_no_issues_except_accents(self):
        for s in SEEDS:
            names = T.make_names(np.random.default_rng(s))
            aud = T.audit_strings(names)
            self.assertEqual(set(aud), {"other_non_ascii"})
            self.assertEqual(len(aud["other_non_ascii"]), 2)

    def test_clean_is_idempotent(self):
        for x in ["\ufeffGata4 ", "Nkx2‐5", unicodedata.normalize("NFD", "Crête"), b"Hand1", "b'Tbx5'"]:
            c = T.clean_string(x)
            self.assertEqual(T.clean_string(c), c)

    def test_truncation(self):
        a = np.array(["Gata4", "Tbx5"])
        n = a.copy()
        n[1] = "Nkx2-5"
        self.assertEqual(str(n[1]), "Nkx2-")  # NumPy silently truncates
        self.assertEqual(str(T.safe_set(a.copy(), 1, "Nkx2-5")[1]), "Nkx2-5")
        self.assertIn(1, T.audit_strings(n)["at_width_limit"])

    def test_one_pass_input(self):
        values = ["0012", "12", "A", "0099"]
        self.assertEqual(T.audit_strings(iter(values)), {"mixed_length_numeric_ids": [2, 4]})

    def test_numeric_ids(self):
        self.assertIn("mixed_length_numeric_ids", T.audit_strings(["0012", "12", "0099"]))
        self.assertNotIn("mixed_length_numeric_ids", T.audit_strings(["0012", "0013"]))


if __name__ == "__main__":
    unittest.main()
