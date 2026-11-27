"""Graded reproduction report: byte-identical, value-identical, within tolerance, or not reproduced.

"Did the rebuild reproduce the submission?" deserves a graded answer. A
rebuilt .npz can differ in bytes but hold identical arrays (container
metadata, member order), hold arrays that differ in the last float bits
(different BLAS or summation order), or hold genuinely different
predictions. This tool compares a reference bundle with a rebuild, file by
file, assigns each artefact one of four levels and reports the worst level
as the overall verdict, with the evidence (max abs / relative difference,
fraction of changed entries, array names) in JSON and a Markdown report
ready to paste into a disclosure.

Levels: 3 byte_identical > 2 value_identical > 1 within_tolerance > 0 not_reproduced.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import pathlib
import tempfile
import zipfile

import numpy as np

LEVELS = {3: "byte_identical", 2: "value_identical", 1: "within_tolerance", 0: "not_reproduced"}


def _arrays(path: pathlib.Path) -> dict | None:
    data = path.read_bytes()
    try:
        if path.suffix == ".npy":
            return {"": np.load(io.BytesIO(data), allow_pickle=False)}
        if path.suffix == ".npz":
            with np.load(io.BytesIO(data), allow_pickle=False) as z:
                return {k: z[k] for k in z.files}
    except (ValueError, zipfile.BadZipFile):
        return None
    return None


def _max_finite(x: np.ndarray) -> float | None:
    """Largest finite entry, or None (JSON null) when there is none, so the report always serialises."""
    f = x[np.isfinite(x)]
    return float(f.max()) if f.size else None


def compare_file(ref: pathlib.Path, new: pathlib.Path, rtol: float, atol: float) -> dict:
    rb, nb = ref.read_bytes(), new.read_bytes()
    if rb == nb:
        return {"level": 3, "evidence": {"sha256": hashlib.sha256(rb).hexdigest()[:16]}}
    ra, na = _arrays(ref), _arrays(new)
    if ra is None or na is None:
        return {"level": 0, "evidence": {"reason": "bytes differ and file is not a readable array container"}}
    if set(ra) != set(na):
        return {"level": 0, "evidence": {"reason": "array names differ",
                                         "missing": sorted(set(ra) - set(na)), "extra": sorted(set(na) - set(ra))}}
    level, ev = 2, {}
    for k in sorted(ra):
        a, b = ra[k], na[k]
        if a.shape != b.shape or a.dtype != b.dtype:
            return {"level": 0, "evidence": {"reason": f"array '{k}' shape/dtype differs",
                                             "ref": [list(a.shape), a.dtype.str], "new": [list(b.shape), b.dtype.str]}}
        if np.array_equal(a, b, equal_nan=a.dtype.kind == "f"):
            continue
        if a.dtype.kind in "fc":
            close = np.isclose(b, a, rtol=rtol, atol=atol, equal_nan=True)
            with np.errstate(all="ignore"):
                diff = np.abs(a.astype(np.float64) - b.astype(np.float64))
                rel = diff / np.maximum(np.abs(a.astype(np.float64)), 1e-300)
            changed = ~((a == b) | (np.isnan(a) & np.isnan(b)))
            ev[k] = {"max_abs_diff": _max_finite(diff), "max_rel_diff": _max_finite(rel),
                     "fraction_changed": float(changed.mean()),
                     "fraction_outside_tolerance": float((~close).mean())}
            level = min(level, 1 if close.all() else 0)
        else:
            ev[k] = {"fraction_changed": float((a != b).mean())}
            level = 0
    return {"level": level, "evidence": ev or {"reason": "bytes differ, all arrays equal"}}


def compare_bundles(ref_dir, new_dir, rtol: float = 1e-6, atol: float = 0.0) -> dict:
    ref_dir, new_dir = pathlib.Path(ref_dir), pathlib.Path(new_dir)
    files = {}
    ref_files = sorted(p.relative_to(ref_dir).as_posix() for p in ref_dir.rglob("*") if p.is_file())
    new_files = {p.relative_to(new_dir).as_posix() for p in new_dir.rglob("*") if p.is_file()}
    for rel in ref_files:
        if rel not in new_files:
            files[rel] = {"level": 0, "evidence": {"reason": "missing in rebuild"}}
        else:
            files[rel] = compare_file(ref_dir / rel, new_dir / rel, rtol, atol)
    extra = sorted(new_files - set(ref_files))
    worst = min((f["level"] for f in files.values()), default=0)
    return {"verdict": LEVELS[worst], "level": worst, "tolerance": {"rtol": rtol, "atol": atol},
            "files": {k: {"level": LEVELS[v["level"]], "evidence": v["evidence"]} for k, v in files.items()},
            "extra_files_in_rebuild": extra}


def to_markdown(report: dict, title: str = "Reproduction report") -> str:
    lines = [f"# {title}", "", f"**Verdict:** `{report['verdict']}` "
             f"(tolerance rtol={report['tolerance']['rtol']:g}, atol={report['tolerance']['atol']:g})", "",
             "| File | Level | Evidence |", "|---|---|---|"]
    for f, v in report["files"].items():
        ev = "; ".join(f"{k}: {json.dumps(x, sort_keys=True)}" for k, x in v["evidence"].items())
        lines.append(f"| `{f}` | {v['level']} | {ev.replace('|', '/')} |")
    if report["extra_files_in_rebuild"]:
        lines += ["", "Extra files in rebuild: " + ", ".join(f"`{x}`" for x in report["extra_files_in_rebuild"])]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- demo
def _build(out: pathlib.Path, seed: int, *, member_order=1, f32_order=False, other_seed=False) -> None:
    rng = np.random.default_rng(seed + (1 if other_seed else 0))
    counts = rng.poisson(2.0, (400, 30)).astype(np.int32)
    w = rng.standard_normal((30, 3)).astype(np.float32)
    x = np.log1p(counts).astype(np.float32)
    if f32_order:   # same maths, different accumulation order (simulates another BLAS / thread count)
        emb = np.stack([sum(x[:, j] * w[j, k] for j in reversed(range(30))) for k in range(3)], 1).astype(np.float32)
    else:
        emb = np.stack([sum(x[:, j] * w[j, k] for j in range(30)) for k in range(3)], 1).astype(np.float32)
    out.mkdir(parents=True, exist_ok=True)
    items = [("counts", counts), ("embedding", emb)][::member_order]
    np.savez(out / "submission.npz", **dict(items))
    (out / "genes.txt").write_text("\n".join(f"Gene{i:02d}" for i in range(30)) + "\n")


def demo(seed: int = 7) -> dict:
    out = {"seed": seed, "rebuilds": {}}
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        _build(t / "ref", seed)
        variants = {"same_code": {}, "npz_member_order_changed": {"member_order": -1},
                    "float_accumulation_order_changed": {"f32_order": True}, "different_seed": {"other_seed": True}}
        md = ""
        for name, kw in variants.items():
            _build(t / name, seed, **kw)
            r = compare_bundles(t / "ref", t / name, rtol=1e-5, atol=1e-5)
            out["rebuilds"][name] = {"verdict": r["verdict"],
                                     "files": {k: v["level"] for k, v in r["files"].items()}}
            if name == "float_accumulation_order_changed":
                emb = r["files"]["submission.npz"]["evidence"].get("embedding", {})
                out["rebuilds"][name]["embedding_max_abs_diff"] = float(f"{emb.get('max_abs_diff', 0.0):.3g}")
                out["rebuilds"][name]["embedding_fraction_changed"] = round(emb.get("fraction_changed", 0.0), 4)
                md = to_markdown(r, "Reproduction report (synthetic example)")
        strict = compare_bundles(t / "ref", t / "float_accumulation_order_changed", rtol=0.0, atol=0.0)
        out["float_change_with_zero_tolerance"] = strict["verdict"]
    out["markdown_preview"] = md.splitlines()
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--ref", help="reference bundle directory (with --new: compare instead of demo)")
    ap.add_argument("--new", help="rebuilt bundle directory")
    ap.add_argument("--rtol", type=float, default=1e-6)
    ap.add_argument("--atol", type=float, default=0.0)
    ap.add_argument("--markdown", action="store_true", help="print Markdown instead of JSON (compare mode)")
    args = ap.parse_args(argv)
    if args.ref and args.new:
        r = compare_bundles(args.ref, args.new, args.rtol, args.atol)
        print(to_markdown(r) if args.markdown else json.dumps(r, indent=2, allow_nan=False))
    else:
        print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
