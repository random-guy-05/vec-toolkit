import importlib.util
import os
import pathlib
import tempfile
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_097_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 27)


class TestBundle(unittest.TestCase):
    def test_roundtrip_exact(self):
        for s in SEEDS:
            arr = T.make_arrays(np.random.default_rng(s), 50, 7)
            with tempfile.TemporaryDirectory() as d:
                p = os.path.join(d, "b.npz")
                T.write_bundle(p, arr, {"stage": "E8.5"})
                got, sch, iss = T.read_bundle(p)
                self.assertEqual(iss, [])
                self.assertEqual(sch["meta"], {"stage": "E8.5"})
                for k in arr:
                    self.assertTrue(np.array_equal(got[k], arr[k])); self.assertEqual(got[k].dtype, arr[k].dtype)

    def test_any_single_value_change_detected(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            a = rng.random((20, 5))
            b = a.copy(); b[rng.integers(20), rng.integers(5)] = np.nextafter(b[0, 0], 2)
            self.assertNotEqual(T._digest(a), T._digest(b))
            self.assertNotEqual(T._digest(a), T._digest(a.astype(np.float32)))
            self.assertNotEqual(T._digest(a), T._digest(a.reshape(5, 20)))
            self.assertEqual(T._digest(a), T._digest(np.asfortranarray(a)))

    def test_cli_cases(self):
        for s in SEEDS:
            r = T.run(s)
            self.assertEqual(r["roundtrip"]["issues"], [])
            self.assertTrue(r["roundtrip"]["exact"])
            self.assertEqual(r["tampered_issues"], ["X: content hash mismatch"])
            self.assertTrue(any("cell_ids length" in x for x in r["short_cell_ids_issues"]))
            self.assertTrue(any("spatial_3D shape" in x for x in r["2d_coords_issues"]))
            self.assertTrue(r["object_dtype"].startswith("refused"))

    def test_missing_schema(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.npz"); np.savez(p, X=np.zeros((2, 2)))
            self.assertEqual(T.read_bundle(p)[2], ["no embedded schema"])


if __name__ == "__main__":
    unittest.main()
