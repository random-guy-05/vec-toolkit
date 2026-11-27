import importlib.util
import pathlib
import sys
import tempfile
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_178", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_178"] = tool
_s.loader.exec_module(tool)


class TestSnapshots(unittest.TestCase):
    def test_demo_across_seeds(self):
        for seed in (0, 7, 50):
            r = tool.demo(seed)
            self.assertEqual(r["snapshot_1"], {"files": 4, "new_objects": 3})   # duplicate deduplicated
            self.assertTrue(r["same_tree_same_id"])
            self.assertEqual(r["resnapshot_new_objects"], 0)
            self.assertEqual(r["snapshot_2_new_objects"], 2)                    # new config + candidate_B
            d = r["diff_1_to_2"]
            self.assertEqual(d["added"], ["preds/candidate_B.npy"])
            self.assertEqual(d["modified"], ["config.json"])
            self.assertEqual(d["renamed"], [["coords.npy", "coords_um.npy"]])
            self.assertEqual(d["removed"], [])
            self.assertTrue(r["restore_v1"]["tree_identical_to_original"])
            self.assertFalse(r["after_object_corruption"]["verify_ok"])
            self.assertEqual(r["after_object_corruption"]["restore_refused_files"], ["coords.npy"])

    def test_resnapshot_keeps_first_label(self):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            (t / "src").mkdir()
            (t / "src" / "a.txt").write_text("x")
            st = tool.SnapshotStore(t / "store")
            a = st.snapshot(t / "src", label="first")
            b = st.snapshot(t / "src", label="second")
            self.assertEqual(a["id"], b["id"])
            self.assertEqual(st.load(a["id"])["label"], "first")

    def test_random_trees_roundtrip(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            with tempfile.TemporaryDirectory() as t:
                t = pathlib.Path(t)
                src = t / "src"
                for i in range(int(rng.integers(3, 12))):
                    p = src / f"d{int(rng.integers(0, 3))}" / f"f{i}.bin"
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(rng.integers(0, 256, int(rng.integers(0, 2000)), dtype=np.uint8).tobytes())
                st = tool.SnapshotStore(t / "store")
                sid = st.snapshot(src)["id"]
                st.restore(sid, t / "out")
                self.assertEqual(tool.tree_hash(src), tool.tree_hash(t / "out"))
                self.assertTrue(st.verify()["ok"])


if __name__ == "__main__":
    unittest.main()
