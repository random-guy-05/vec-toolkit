import importlib.util
import pathlib
import tempfile
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_100_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7)


def status(rows):
    return {r["check"]: r["status"] for r in rows}


class TestChecklist(unittest.TestCase):
    def test_clean_passes_broken_fails_expected_checks(self):
        for s in SEEDS:
            r = T.run(s)
            self.assertEqual(r["clean"]["overall"], "pass", r["clean"])
            st = status(r["broken"]["rows"])
            self.assertEqual(st["gene_panel"], "fail")
            self.assertEqual(st["coord_units"], "fail")
            self.assertEqual(st["row_alignment"], "warn")
            self.assertEqual(st["arrays"], "pass")
            self.assertEqual(r["broken"]["overall"], "fail")

    def test_array_errors_short_circuit(self):
        r = T.run(3)
        st = status(r["nan_case"]["rows"])
        self.assertEqual(st, {"arrays": "fail", "remaining": "skipped"})

    def test_size_budget(self):
        rng = np.random.default_rng(0)
        X, g, c, C = T.make_submission(rng, 600, 30)
        rows = T.run_checklist(X, g, c, C, g, byte_budget=1000)
        self.assertEqual(status(rows)["size"], "fail")

    def test_missing_siblings_are_unavailable(self):
        rng = np.random.default_rng(0)
        X, g, c, C = T.make_submission(rng, 300, 20)
        with tempfile.TemporaryDirectory() as d:
            rows = T.run_checklist(X, g, c, C, g, byte_budget=10 ** 9, root=d)
        self.assertTrue(all(r["status"] == "unavailable" for r in rows))
        self.assertEqual(T.overall(rows), "warn")


if __name__ == "__main__":
    unittest.main()
