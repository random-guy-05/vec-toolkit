import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_084_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 9)


class TestSchema(unittest.TestCase):
    def test_clean_tables_pass(self):
        for s in SEEDS:
            obs, var = T.make_tables(np.random.default_rng(s))
            self.assertTrue(T.validate_table(obs, T.OBS_SCHEMA)["ok"])
            self.assertTrue(T.validate_table(var, T.VAR_SCHEMA)["ok"])

    def test_each_defect_fails_with_its_code(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            obs, var = T.make_tables(rng)
            for label, o, v, code in T.defects(rng, obs, var):
                rep = T.validate_table(o, T.OBS_SCHEMA)
                self.assertFalse(rep["ok"], label)
                self.assertIn(code, {i["code"] for i in rep["issues"]}, (s, label))

    def test_counts_exact(self):
        tab = {"x": np.array([1.0, np.nan, 3.0, np.nan]), "y": np.array(["a", "b", "a", "c"])}
        sch = {"x": {"kind": "float"}, "y": {"kind": "str", "unique": True, "allowed": ["a", "b"]}}
        rep = T.validate_table(tab, sch)
        got = {i["code"]: i["count"] for i in rep["issues"]}
        self.assertEqual(got, {"nulls": 2, "not_unique": 2, "not_allowed": 1})

    def test_optional_nullable_column(self):
        tab = {"cell_id": np.array(["a", "b"]), "batch": np.array(["b1", ""], dtype=object)}
        sch = {"cell_id": {"kind": "str", "unique": True}, "batch": {"kind": "str", "nullable": True, "required": False}}
        self.assertTrue(T.validate_table(tab, sch)["ok"])
        self.assertTrue(T.validate_table({"cell_id": tab["cell_id"]}, sch)["ok"])

    def test_int_coercion_requires_integers(self):
        a = np.array(["1", "2.5"])
        self.assertEqual(T._coercible(a, "int"), 0.5)
        self.assertEqual(T._coercible(a, "float"), 1.0)


if __name__ == "__main__":
    unittest.main()
