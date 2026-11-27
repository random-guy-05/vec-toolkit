# Toolkit 178 — Snapshots without git: a content-addressed store with diff, restore and verify

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Large prediction files and intermediate arrays rarely belong in git (size, LFS quotas), yet "which exact files did we have when we built candidate B?" is a common question at the end of a challenge. This item answers it with a store that needs nothing but Python and NumPy.

## Why it matters for the next edition
During the build of a submission, working directories hold many candidate predictions, coordinate files and configs that change daily. A snapshot taken before each tuning step lets a team restore the exact state used for a disclosed file, see what changed between two states, and detect a silently corrupted array before it is used.

## What the tool does
`SnapshotStore(root).snapshot(src, label="", parent=None)` walks `src`, stores each file once under `objects/<h[:2]>/<sha256>` (atomic write), and writes a record `snapshots/<id>.json` with each path's hash, size and mode. The id is the first 20 hex characters of the SHA-256 of `{files, parent}`; the label is outside the hashed body and the first label written for an id is kept.

- `diff(a, b)`: added, removed, modified and renamed (a removed and an added path with the same hash), plus the unchanged count.
- `restore(sid, dest)`: rewrites the files, refusing any object whose bytes no longer match its hash.
- `verify()`: re-hashes every object that a snapshot references.
- `tree_hash(root)`: a hash of a directory's contents, for comparisons.

The demo snapshots a four-file work directory (two candidates have identical content), re-snapshots it, changes the config, renames a file and adds a candidate, then flips one byte inside a stored object.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/178-snapshot-store/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "snapshot_1": {
        "files": 4,
        "new_objects": 3
      },
      "same_tree_same_id": true,
      "resnapshot_new_objects": 0,
      "snapshot_2_new_objects": 2,
      "diff_1_to_2": {
        "added": [
          "preds/candidate_B.npy"
        ],
        "removed": [],
        "modified": [
          "config.json"
        ],
        "renamed": [
          [
            "coords.npy",
            "coords_um.npy"
          ]
        ],
        "unchanged": 2
      },
      "restore_v1": {
        "restored": 4,
        "tree_identical_to_original": true
      },
      "after_object_corruption": {
        "verify_ok": false,
        "corrupt_objects": 1,
        "restore_refused_files": [
          "coords.npy"
        ]
      }
    }

## Reading the result
- The first snapshot has 4 files but only 3 new objects: the duplicate prediction is stored once.
- Re-snapshotting the same tree gives the same id (`same_tree_same_id: true`) and no new objects.
- The second snapshot adds 2 objects (the new config and the new candidate). The diff reports one added file (`preds/candidate_B.npy`), one modified (`config.json`), one rename (`coords.npy` to `coords_um.npy`, detected by hash, not as a delete plus an add) and 2 unchanged files.
- Restoring snapshot 1 gives a tree identical to the original (`tree_identical_to_original: true`).
- After one flipped byte in a stored object, `verify` fails with 1 corrupt object, and `restore` refuses exactly that file (`coords.npy`) instead of silently writing bad bytes.

## Use it on your own predictions
    from tool import SnapshotStore
    store = SnapshotStore("../snapshots")            # keep it outside the directory you snapshot
    s1 = store.snapshot("work", label="before tuning")
    s2 = store.snapshot("work", label="after tuning", parent=s1["id"])
    store.diff(s1["id"], s2["id"]); store.restore(s1["id"], "work_restored"); store.verify()
Keep the store on a different disk or sync target from the working directory if you want protection from disk loss.

## Limits
- No deletion or garbage collection of objects; the store only grows.
- Files are read whole into memory; for very large arrays, a chunked hasher would be needed.
- Only regular files and permission bits are stored: symlinks, ownership and timestamps are not preserved.
- The snapshot id includes the parent, so the same tree under a different parent gets another id.
- Integrity is against accidental corruption, not against someone editing both objects and records.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
