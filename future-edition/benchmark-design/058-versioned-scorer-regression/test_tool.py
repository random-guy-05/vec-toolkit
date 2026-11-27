import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("bd058_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestRegression(unittest.TestCase):
    def test_statuses(self):
        for s in range(4):
            r = tool.run_demo(s)["reports"]
            self.assertEqual([x["status"] for x in r], ["PASS", "PASS", "FAIL", "PASS_DECLARED_CHANGE"])
            self.assertEqual(r[0]["n_changed"], 0)
            self.assertGreaterEqual(r[2]["n_changed"], 6)

    def test_tamper_detected(self):
        for s in range(3):
            t = tool.run_demo(s)["tampered_fixture_report"]
            self.assertEqual(t["status"], "FAIL")
            self.assertEqual(t["hash_mismatch"], ["tiny_n"])

    def test_hash_sensitive_to_shape(self):
        import numpy as np
        a = np.zeros((2, 3))
        self.assertNotEqual(tool.array_hash(a), tool.array_hash(a.reshape(3, 2)))


if __name__ == "__main__":
    unittest.main()
