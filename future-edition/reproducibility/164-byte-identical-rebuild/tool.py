"""Byte-identical rebuild checker: build twice in fresh directories, then localise any difference.

"Rebuild the submission from the locked prompt and compare" only helps if a
mismatch tells you where to look. This checker runs a builder N times, each in
its own empty directory, hashes every output file, and for each differing file
reports the first differing byte offset, the number of differing bytes and a
short hex window around the first difference. Missing and extra files are
reported separately.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import tempfile
from typing import Callable

import numpy as np


def tree_digest(root) -> dict:
    """{relative posix path: sha256} for every regular file under root."""
    root = pathlib.Path(root)
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


def first_difference(a: bytes, b: bytes, window: int = 8) -> dict:
    n = min(len(a), len(b))
    av = np.frombuffer(a[:n], dtype=np.uint8)
    bv = np.frombuffer(b[:n], dtype=np.uint8)
    neq = np.flatnonzero(av != bv)
    if neq.size == 0 and len(a) == len(b):
        return {"identical": True}
    off = int(neq[0]) if neq.size else n
    lo = max(0, off - window)
    return {
        "identical": False,
        "first_offset": off,
        "differing_bytes_in_common_prefix": int(neq.size),
        "size_a": len(a), "size_b": len(b),
        "hex_a": a[lo:off + window].hex(), "hex_b": b[lo:off + window].hex(),
        "ascii_a": _printable(a[lo:off + window]), "ascii_b": _printable(b[lo:off + window]),
        "window_start": lo,
    }


def _printable(b: bytes) -> str:
    return "".join(chr(c) if 32 <= c < 127 else "." for c in b)


def compare_trees(a, b) -> dict:
    a, b = pathlib.Path(a), pathlib.Path(b)
    da, db = tree_digest(a), tree_digest(b)
    missing = sorted(set(da) - set(db))
    extra = sorted(set(db) - set(da))
    differing = {}
    for rel in sorted(set(da) & set(db)):
        if da[rel] != db[rel]:
            differing[rel] = first_difference((a / rel).read_bytes(), (b / rel).read_bytes())
    return {"identical": not (missing or extra or differing), "missing_in_rebuild": missing,
            "extra_in_rebuild": extra, "differing": differing,
            "matching_files": sorted(r for r in set(da) & set(db) if da[r] == db[r])}


def rebuild_check(builder: Callable[[pathlib.Path, int], None], n_runs: int = 2) -> dict:
    """builder(out_dir, run_index) writes files into out_dir. Run index is passed
    only so demos can simulate run-to-run differences; a real builder ignores it."""
    with tempfile.TemporaryDirectory() as tmp:
        dirs = []
        for i in range(n_runs):
            d = pathlib.Path(tmp) / f"run{i}"
            d.mkdir()
            builder(d, i)
            dirs.append(d)
        comps = [compare_trees(dirs[0], d) for d in dirs[1:]]
        digests = [tree_digest(d) for d in dirs]
    return {"identical": all(c["identical"] for c in comps), "comparisons": comps,
            "tree_sha256": [hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:16]
                            for d in digests]}


# ---------------------------------------------------------------- demo builders
def make_builders(seed: int):
    genes = [f"Gene{i:03d}" for i in range(30)]

    def predictions(seed_):
        rng = np.random.default_rng(seed_)
        return rng.poisson(3.0, (200, len(genes))).astype(np.int32)

    def clean(out: pathlib.Path, run: int) -> None:
        np.save(out / "pred.npy", predictions(seed))
        (out / "genes.txt").write_text("\n".join(genes) + "\n")
        (out / "report.json").write_text(json.dumps({"seed": seed, "n_genes": len(genes)}, sort_keys=True))

    def leaky(out: pathlib.Path, run: int) -> None:
        # Same predictions, but (a) a build timestamp in the report and (b) gene
        # order taken from an unordered container (simulated by a per-run shuffle).
        np.save(out / "pred.npy", predictions(seed))
        order = np.random.default_rng(seed * 1000 + run).permutation(len(genes))
        (out / "genes.txt").write_text("\n".join(genes[i] for i in order) + "\n")
        stamp = f"2000-01-01T00:00:{10 + 7 * run:02d}Z"
        (out / "report.json").write_text(json.dumps({"built_at": stamp, "n_genes": len(genes), "seed": seed},
                                                    sort_keys=True))

    def unseeded(out: pathlib.Path, run: int) -> None:
        # Seed forgotten in one step: predictions change between runs.
        np.save(out / "pred.npy", predictions(seed + run))
        (out / "genes.txt").write_text("\n".join(genes) + "\n")
        (out / "report.json").write_text(json.dumps({"seed": seed, "n_genes": len(genes)}, sort_keys=True))

    return {"clean": clean, "timestamp_and_order": leaky, "forgotten_seed": unseeded}


def demo(seed: int = 7) -> dict:
    out = {"seed": seed, "builders": {}}
    for name, b in make_builders(seed).items():
        r = rebuild_check(b, n_runs=2)
        c = r["comparisons"][0]
        out["builders"][name] = {
            "identical": r["identical"],
            "matching_files": c["matching_files"],
            "differing_files": {k: {kk: v[kk] for kk in ("first_offset", "differing_bytes_in_common_prefix",
                                                          "ascii_a", "ascii_b")}
                                for k, v in c["differing"].items()},
        }
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
