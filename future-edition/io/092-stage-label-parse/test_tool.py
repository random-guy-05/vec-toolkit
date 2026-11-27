import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_092_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 30)


class TestStage(unittest.TestCase):
    def test_all_spellings_agree(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            for d in np.arange(6.0, 15.01, 0.25):
                labels = {T.parse_stage(sp)["label"] for sp in T.spellings(float(d), rng)}
                self.assertEqual(labels, {T.canonical(float(d))})

    def test_canonical_roundtrip(self):
        for d in np.arange(0, 21.01, 0.25):
            self.assertEqual(T.parse_stage(T.canonical(float(d)))["day"], float(d))
        self.assertEqual(T.canonical(8.0), "E8.0"); self.assertEqual(T.canonical(8.25), "E8.25")

    def test_range(self):
        r = T.parse_stage("E8.5-E9.0")
        self.assertEqual((r["lo"], r["hi"], r["day"], r["kind"]), (8.5, 9.0, 8.75, "range"))
        self.assertEqual(T.parse_stage("e8.5 to 9")["day"], 8.75)

    def test_rejections(self):
        for b in ["E825", "P0", "adult", "E9.5-E8.5", "E8-25", "E30", "", "stage"]:
            with self.assertRaises(T.StageError, msg=b):
                T.parse_stage(b)

    def test_string_sort_is_wrong_numeric_is_monotone(self):
        for s in SEEDS:
            r = T.run(s)
            days = [T.parse_stage(x)["day"] for x in r["numeric_sorted"]]
            self.assertEqual(days, sorted(days))
            self.assertNotEqual(r["string_sorted"], r["numeric_sorted"])
            self.assertEqual(r["parsed_correctly"], r["n_spellings"])

    def test_off_grid_warning(self):
        self.assertTrue(T.parse_stage("E8.3")["warnings"])
        self.assertFalse(T.parse_stage("E8.75")["warnings"])


if __name__ == "__main__":
    unittest.main()
