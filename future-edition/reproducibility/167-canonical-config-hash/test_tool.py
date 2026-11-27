import copy
import importlib.util
import pathlib
import sys
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_167", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_167"] = tool
_s.loader.exec_module(tool)


def _leaves(obj, path=()):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _leaves(v, path + (k,))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _leaves(v, path + (i,))
    else:
        yield path, obj


def _set(obj, path, val):
    for p in path[:-1]:
        obj = obj[p]
    obj[path[-1]] = val


class TestConfigHash(unittest.TestCase):
    def test_invariant_to_key_order_across_seeds(self):
        for seed in range(6):
            rng = np.random.default_rng(seed)
            cfg = tool.base_config(rng)
            for _ in range(5):
                self.assertEqual(tool.config_hash(cfg), tool.config_hash(tool._shuffle_keys(copy.deepcopy(cfg), rng)))

    def test_every_semantic_leaf_change_changes_hash(self):
        for seed in range(4):
            cfg = tool.base_config(np.random.default_rng(seed))
            h = tool.config_hash(cfg)
            for path, val in _leaves(cfg):
                if path[0] in tool.DEFAULT_IGNORE:
                    continue
                c = copy.deepcopy(cfg)
                new = (not val) if isinstance(val, bool) else (val + "_x" if isinstance(val, str) else val + 1)
                _set(c, path, new)
                self.assertNotEqual(tool.config_hash(c), h, path)

    def test_ignored_keys_and_representations(self):
        cfg = tool.base_config(np.random.default_rng(0))
        self.assertEqual(tool.config_hash(cfg), tool.config_hash({**cfg, "verbose": True, "log_dir": "elsewhere"}))
        self.assertEqual(tool.canonicalize(-0.0), 0)
        self.assertEqual(tool.canonicalize(np.float32(2.0)), 2)
        self.assertEqual(tool.canonicalize((1, 2)), [1, 2])
        self.assertNotEqual(tool.config_hash({"a": 0.1 + 0.2}), tool.config_hash({"a": 0.3}))
        for bad in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                tool.config_hash({"a": bad})

    def test_demo_expectations(self):
        for seed in (1, 7):
            t = tool.demo(seed)["same_hash_as_base"]
            for k in ("keys_reordered", "tuple_instead_of_list", "numpy_scalars", "integral_float", "ignored_keys_changed"):
                self.assertTrue(t[k]["canonical_same"], k)
            for k in ("alpha_changed_in_last_digit", "weights_changed", "stage_order_swapped"):
                self.assertFalse(t[k]["canonical_same"], k)


if __name__ == "__main__":
    unittest.main()
