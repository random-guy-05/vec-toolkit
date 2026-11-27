import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_081_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)

SEEDS = (0, 1, 2, 7, 11)


class TestValidator(unittest.TestCase):
    def test_clean_has_no_errors(self):
        for s in SEEDS:
            X, g, c, C = T.make_submission(np.random.default_rng(s))
            rep = T.validate_arrays(X, g, c, C, max_cells=500)
            self.assertTrue(rep["ok"], rep)

    def test_each_defect_detected_with_exact_count(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            X, g, c, C = T.make_submission(rng)
            for name, Xa, ga, ca, Ca, code, count in T.corrupted_variants(rng, X, g, c, C):
                rep = T.validate_arrays(Xa, ga, ca, Ca, max_cells=500)
                hit = [i for i in rep["issues"] if i["code"] == code]
                self.assertTrue(hit, (s, name, rep))
                self.assertEqual(hit[0]["count"], count, (s, name))

    def test_errors_vs_warnings(self):
        X, g, c, C = T.make_submission(np.random.default_rng(3))
        Xa = X.copy(); Xa[0] = 0
        self.assertTrue(T.validate_arrays(Xa, g, c, C)["ok"])  # all-zero cell is a warning
        Xa[0, 0] = np.inf
        self.assertFalse(T.validate_arrays(Xa, g, c, C)["ok"])

    def test_cell_limit(self):
        X, g, c, C = T.make_submission(np.random.default_rng(4), n=120)
        rep = T.validate_arrays(X, g, c, C, max_cells=100)
        hit = [i for i in rep["issues"] if i["code"] == "too_many_cells"]
        self.assertEqual(hit[0]["count"], 20)

    def test_cli_payload(self):
        out = T.run(7)
        self.assertTrue(out["all_detected"])
        self.assertTrue(all(r["count_ok"] for r in out["variants"]))


if __name__ == "__main__":
    unittest.main()
