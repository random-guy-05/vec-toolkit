import importlib.util
import pathlib
import sys
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_168", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_168"] = tool
_s.loader.exec_module(tool)


class TestCache(unittest.TestCase):
    def test_demo_across_seeds(self):
        for seed in (0, 7, 99):
            r = tool.demo(seed)
            ev = {e["step"]: e for e in r["events"]}
            self.assertTrue(all(e["content_cache_correct"] for e in r["events"]))
            self.assertFalse(ev["input_changed"]["naive_cache_correct"])
            self.assertFalse(ev["code_changed_same_name"]["naive_cache_correct"])
            self.assertEqual(r["content_cache_stats"], {"hits": 1, "misses": 5, "corrupt_recomputed": 1})
            self.assertTrue(r["function_digests_differ"])

    def test_array_digest_sensitive_to_dtype_and_shape(self):
        a = np.arange(12, dtype=np.int32)
        self.assertNotEqual(tool.array_digest(a), tool.array_digest(a.astype(np.int64)))
        self.assertNotEqual(tool.array_digest(a), tool.array_digest(a.reshape(3, 4)))
        self.assertEqual(tool.array_digest(a.reshape(3, 4)), tool.array_digest(np.asfortranarray(a.reshape(3, 4))))

    def test_function_digest_stable_and_body_sensitive(self):
        def f(x):
            return x + 1

        def g(x):
            return x + 2
        g.__qualname__ = f.__qualname__
        self.assertEqual(tool.function_digest(f), tool.function_digest(f))
        self.assertNotEqual(tool.function_digest(f), tool.function_digest(g))


if __name__ == "__main__":
    unittest.main()
