"""Snapshots without git: a content-addressed store for work directories, with diff, restore and verify.

Large prediction files and intermediate arrays rarely belong in git (size,
LFS quotas), yet "which exact files did we have when we built candidate
B?" is a common question at the end of a challenge. This store snapshots a
directory into deduplicated objects named by SHA-256 plus a small JSON
snapshot record (file -> hash, size, mode). Snapshot ids depend only on
the tree content and the declared parent (labels and times are kept outside
the hashed body), so the same tree with the same parent always gets the same id. It supports diff (added, removed, modified,
renamed), byte-verified restore, and a store-wide integrity check.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import shutil
import tempfile

import numpy as np


def _sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


class SnapshotStore:
    def __init__(self, root):
        self.root = pathlib.Path(root)
        (self.root / "objects").mkdir(parents=True, exist_ok=True)
        (self.root / "snapshots").mkdir(exist_ok=True)

    def _obj(self, h: str) -> pathlib.Path:
        return self.root / "objects" / h[:2] / h

    def snapshot(self, src, label: str = "", parent: str | None = None) -> dict:
        src = pathlib.Path(src)
        files, new_objects = {}, 0
        for p in sorted(src.rglob("*")):
            if not p.is_file():
                continue
            data = p.read_bytes()
            h = _sha_bytes(data)
            o = self._obj(h)
            if not o.exists():
                o.parent.mkdir(exist_ok=True)
                tmp = o.with_suffix(".tmp"); tmp.write_bytes(data); os.replace(tmp, o)
                new_objects += 1
            files[p.relative_to(src).as_posix()] = {"sha256": h, "bytes": len(data),
                                                    "mode": oct(p.stat().st_mode & 0o777)}
        body = {"files": files, "parent": parent}
        sid = _sha_bytes(json.dumps(body, sort_keys=True).encode())[:20]
        rec = {"id": sid, **body, "label": label}
        rec_path = self.root / "snapshots" / f"{sid}.json"
        if not rec_path.exists():            # first label wins; re-snapshotting never rewrites a record
            rec_path.write_text(json.dumps(rec, sort_keys=True, indent=1))
        return {"id": sid, "files": len(files), "new_objects": new_objects}

    def load(self, sid: str) -> dict:
        return json.loads((self.root / "snapshots" / f"{sid}.json").read_text())

    def list(self) -> list[dict]:
        return [{"id": r["id"], "label": r["label"], "files": len(r["files"])}
                for r in (json.loads(p.read_text()) for p in sorted((self.root / "snapshots").glob("*.json")))]

    def diff(self, a: str, b: str) -> dict:
        fa, fb = self.load(a)["files"], self.load(b)["files"]
        removed = sorted(set(fa) - set(fb))
        added = sorted(set(fb) - set(fa))
        modified = sorted(k for k in set(fa) & set(fb) if fa[k]["sha256"] != fb[k]["sha256"])
        renamed = []
        by_hash_removed = {fa[k]["sha256"]: k for k in removed}
        for k in list(added):
            h = fb[k]["sha256"]
            if h in by_hash_removed:
                old = by_hash_removed.pop(h)
                renamed.append([old, k]); added.remove(k); removed.remove(old)
        return {"added": added, "removed": removed, "modified": modified, "renamed": renamed,
                "unchanged": len(set(fa) & set(fb)) - len(modified)}

    def restore(self, sid: str, dest) -> dict:
        dest = pathlib.Path(dest)
        bad = []
        for rel, e in self.load(sid)["files"].items():
            data = self._obj(e["sha256"]).read_bytes()
            if _sha_bytes(data) != e["sha256"]:
                bad.append(rel); continue
            out = dest / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            os.chmod(out, int(e["mode"], 8))
        return {"restored": len(self.load(sid)["files"]) - len(bad), "corrupt": bad}

    def verify(self) -> dict:
        corrupt, missing = [], []
        referenced = {e["sha256"] for p in (self.root / "snapshots").glob("*.json")
                      for e in json.loads(p.read_text())["files"].values()}
        for h in sorted(referenced):
            o = self._obj(h)
            if not o.exists():
                missing.append(h[:12])
            elif _sha_bytes(o.read_bytes()) != h:
                corrupt.append(h[:12])
        return {"ok": not corrupt and not missing, "objects_checked": len(referenced),
                "corrupt": corrupt, "missing": missing}


def tree_hash(root) -> str:
    root = pathlib.Path(root)
    return _sha_bytes(json.dumps({p.relative_to(root).as_posix(): _sha_bytes(p.read_bytes())
                                  for p in sorted(root.rglob("*")) if p.is_file()}, sort_keys=True).encode())


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        work, store = t / "work", SnapshotStore(t / "store")
        (work / "preds").mkdir(parents=True)
        shared = rng.poisson(2, (300, 20)).astype(np.int32)
        np.save(work / "preds/candidate_A.npy", shared)
        np.save(work / "preds/candidate_A_copy.npy", shared)          # duplicate content
        np.save(work / "coords.npy", rng.normal(size=(300, 3)).astype(np.float32))
        (work / "config.json").write_text(json.dumps({"alpha": 0.3, "seed": seed}, sort_keys=True))
        v1_tree = tree_hash(work)
        s1 = store.snapshot(work, label="before tuning")
        s1_again = store.snapshot(work, label="same tree, other label")

        (work / "config.json").write_text(json.dumps({"alpha": 0.45, "seed": seed}, sort_keys=True))
        os.replace(work / "coords.npy", work / "coords_um.npy")
        np.save(work / "preds/candidate_B.npy", shared + 1)
        s2 = store.snapshot(work, label="after tuning", parent=s1["id"])
        d = store.diff(s1["id"], s2["id"])

        restored = t / "restored_v1"
        r = store.restore(s1["id"], restored)
        same_tree = tree_hash(restored) == v1_tree

        obj = store._obj(store.load(s1["id"])["files"]["coords.npy"]["sha256"])
        b = bytearray(obj.read_bytes()); b[200] ^= 0x10; obj.write_bytes(bytes(b))
        v = store.verify()
        r_bad = store.restore(s1["id"], t / "restored_bad")
    return {
        "seed": seed,
        "snapshot_1": {"files": s1["files"], "new_objects": s1["new_objects"]},
        "same_tree_same_id": s1["id"] == s1_again["id"],
        "resnapshot_new_objects": s1_again["new_objects"],
        "snapshot_2_new_objects": s2["new_objects"],
        "diff_1_to_2": d,
        "restore_v1": {"restored": r["restored"], "tree_identical_to_original": same_tree},
        "after_object_corruption": {"verify_ok": v["ok"], "corrupt_objects": len(v["corrupt"]),
                                    "restore_refused_files": r_bad["corrupt"]},
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
