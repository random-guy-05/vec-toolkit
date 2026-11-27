"""Run manifest: input/output SHA-256 hashes, parameter hash and a verifier.

A manifest written at the end of every run answers the audit question "which
exact files went in and which exact files came out?". The verifier re-hashes
the files later and reports modified, missing and undeclared files. Paths are
stored relative to the run root (POSIX separators), so the manifest is
portable and does not reveal local directory names. Volatile fields such as
timestamps live in a separate section that is excluded from the manifest
digest, so two identical runs get the same digest.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import tempfile

import numpy as np

CHUNK = 1 << 20


def sha256_file(path: str | os.PathLike) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            h.update(block)
    return h.hexdigest()


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _entry(root: pathlib.Path, rel: str) -> dict:
    p = root / rel
    return {"path": pathlib.PurePosixPath(*pathlib.Path(rel).parts).as_posix(),
            "bytes": p.stat().st_size, "sha256": sha256_file(p)}


def build_manifest(root, inputs, outputs, params: dict, command: list[str],
                   volatile: dict | None = None) -> dict:
    """inputs/outputs: paths relative to root. Returns the manifest dict."""
    root = pathlib.Path(root)
    body = {
        "schema": "run-manifest/1",
        "command": list(command),
        "params": params,
        "params_sha256": hashlib.sha256(canonical(params)).hexdigest(),
        "inputs": sorted((_entry(root, r) for r in inputs), key=lambda e: e["path"]),
        "outputs": sorted((_entry(root, r) for r in outputs), key=lambda e: e["path"]),
    }
    return {**body, "manifest_sha256": hashlib.sha256(canonical(body)).hexdigest(),
            "volatile": volatile or {}}


def manifest_digest_ok(m: dict) -> bool:
    body = {k: v for k, v in m.items() if k not in ("manifest_sha256", "volatile")}
    return hashlib.sha256(canonical(body)).hexdigest() == m["manifest_sha256"]


def verify_manifest(root, m: dict, output_dir: str | None = None) -> dict:
    """Re-hash every listed file. If output_dir (relative) is given, also list
    files inside it that the manifest does not declare."""
    root = pathlib.Path(root)
    status = {}
    for section in ("inputs", "outputs"):
        for e in m[section]:
            p = root / e["path"]
            if not p.exists():
                s = "missing"
            elif sha256_file(p) != e["sha256"]:
                s = "modified"
            else:
                s = "ok"
            status[f"{section[:-1]}:{e['path']}"] = s
    undeclared = []
    if output_dir is not None:
        declared = {e["path"] for e in m["outputs"]}
        base = root / output_dir
        for p in sorted(base.rglob("*")):
            if p.is_file():
                rel = p.relative_to(root).as_posix()
                if rel not in declared:
                    undeclared.append(rel)
    ok = all(s == "ok" for s in status.values()) and not undeclared and manifest_digest_ok(m)
    return {"ok": ok, "digest_ok": manifest_digest_ok(m), "files": status, "undeclared_outputs": undeclared}


# ---------------------------------------------------------------- demo
def _toy_pipeline(root: pathlib.Path, params: dict) -> list[str]:
    counts = np.load(root / "inputs/counts.npy")
    labels = np.load(root / "inputs/labels.npy")
    norm = np.log1p(counts / counts.sum(1, keepdims=True) * params["target_sum"])
    k = int(labels.max()) + 1
    means = np.stack([norm[labels == c].mean(0) for c in range(k)])
    (root / "outputs").mkdir(exist_ok=True)
    np.save(root / "outputs/type_means.npy", means.astype(np.float32))
    with open(root / "outputs/summary.json", "w") as f:
        json.dump({"n_cells": int(counts.shape[0]), "n_types": k}, f, sort_keys=True)
    return ["outputs/summary.json", "outputs/type_means.npy"]


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    params = {"target_sum": 1e4, "n_types": 4}
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        (root / "inputs").mkdir()
        np.save(root / "inputs/counts.npy", rng.poisson(2.0, (300, 25)).astype(np.int32) + 1)
        np.save(root / "inputs/labels.npy", rng.integers(0, 4, 300).astype(np.int16))
        ins = ["inputs/counts.npy", "inputs/labels.npy"]
        outs = _toy_pipeline(root, params)
        cmd = ["python3", "pipeline.py", "--seed", str(seed)]
        m1 = build_manifest(root, ins, outs, params, cmd, volatile={"started_utc": "2000-01-01T00:00:00Z"})
        m2 = build_manifest(root, ins, outs, params, cmd, volatile={"started_utc": "2000-01-02T09:30:00Z"})
        clean = verify_manifest(root, m1, "outputs")

        # tamper: flip one byte of an input, delete an output, add an undeclared file
        p = root / "inputs/labels.npy"
        b = bytearray(p.read_bytes()); b[-1] ^= 0x01; p.write_bytes(bytes(b))
        (root / "outputs/summary.json").unlink()
        (root / "outputs/scratch_debug.npy").write_bytes(b"\x00" * 16)
        dirty = verify_manifest(root, m1, "outputs")

        m_edit = json.loads(json.dumps(m1)); m_edit["params"]["target_sum"] = 1e6
        portable = all(not e["path"].startswith("/") for e in m1["inputs"] + m1["outputs"])
    return {
        "seed": seed,
        "manifest_sha256_prefix": m1["manifest_sha256"][:16],
        "params_sha256_prefix": m1["params_sha256"][:16],
        "digest_ignores_volatile_section": m1["manifest_sha256"] == m2["manifest_sha256"],
        "paths_relative": portable,
        "clean_verify": {"ok": clean["ok"], "files": clean["files"]},
        "after_tamper": {"ok": dirty["ok"], "files": dirty["files"],
                         "undeclared_outputs": dirty["undeclared_outputs"]},
        "edited_params_detected": not manifest_digest_ok(m_edit),
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
