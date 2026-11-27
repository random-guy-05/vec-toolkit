"""Stepwise replay: record every intermediate once, then find the first step that no longer reproduces.

When a rebuild does not match, an end-to-end rerun shows that every
downstream file differs, which hides where the change entered. Recording
each step's output (bytes plus SHA-256) during the original run allows a
stepwise replay: step i is re-executed on the *recorded* output of step
i-1, so a change in step i is reported at step i only, even when it would
propagate through all later steps. The demo records a five-step synthetic
pipeline, then replays it after a simulated library change in one step.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import pathlib
import tempfile
from typing import Callable

import numpy as np

Step = tuple[str, Callable[[np.ndarray, int], np.ndarray]]


def _bytes(a: np.ndarray) -> bytes:
    buf = io.BytesIO(); np.save(buf, np.ascontiguousarray(a), allow_pickle=False); return buf.getvalue()


def _load(b: bytes) -> np.ndarray:
    return np.load(io.BytesIO(b), allow_pickle=False)


def record(steps: list[Step], x0: np.ndarray, seed: int, store: pathlib.Path) -> list[dict]:
    store.mkdir(parents=True, exist_ok=True)
    (store / "input.npy").write_bytes(_bytes(x0))
    x, rec = x0, []
    for i, (name, fn) in enumerate(steps):
        x = fn(x, seed)
        b = _bytes(x)
        (store / f"{i:02d}_{name}.npy").write_bytes(b)
        rec.append({"step": i, "name": name, "sha256": hashlib.sha256(b).hexdigest()})
    return rec


def _diff(a: np.ndarray, b: np.ndarray) -> float | None:
    if a.shape != b.shape:
        return None
    return float(np.max(np.abs(a.astype(np.float64) - b.astype(np.float64)))) if a.size else 0.0


def replay_stepwise(steps: list[Step], seed: int, store: pathlib.Path, rec: list[dict]) -> list[dict]:
    out = []
    prev = _load((store / "input.npy").read_bytes())
    for i, (name, fn) in enumerate(steps):
        recorded = _load((store / f"{i:02d}_{name}.npy").read_bytes())
        y = fn(prev, seed)
        same = hashlib.sha256(_bytes(y)).hexdigest() == rec[i]["sha256"]
        out.append({"step": i, "name": name, "reproduces": same, "max_abs_diff": _diff(y, recorded)})
        prev = recorded          # continue from the RECORDED intermediate
    return out


def replay_end_to_end(steps: list[Step], seed: int, store: pathlib.Path, rec: list[dict]) -> list[dict]:
    x = _load((store / "input.npy").read_bytes())
    out = []
    for i, (name, fn) in enumerate(steps):
        x = fn(x, seed)
        recorded = _load((store / f"{i:02d}_{name}.npy").read_bytes())
        out.append({"step": i, "name": name,
                    "reproduces": hashlib.sha256(_bytes(x)).hexdigest() == rec[i]["sha256"],
                    "max_abs_diff": _diff(x, recorded)})
    return out


def first_divergence(report: list[dict]) -> int | None:
    return next((r["step"] for r in report if not r["reproduces"]), None)


# ---------------------------------------------------------------- toy pipeline
def normalise(x, seed):
    return np.log1p(x / x.sum(1, keepdims=True) * 1e4)


def project(x, seed, dtype=np.float64):
    basis = np.random.default_rng(seed).standard_normal((x.shape[1], 6))
    return (x.astype(dtype) @ basis.astype(dtype)).astype(np.float64)


def cluster(z, seed, k=5, iters=15):
    c = z[np.random.default_rng(seed + 1).choice(len(z), k, replace=False)]
    for _ in range(iters):
        lab = np.argmin(((z[:, None] - c[None]) ** 2).sum(-1), 1)
        c = np.stack([z[lab == j].mean(0) if (lab == j).any() else c[j] for j in range(k)])
    return np.concatenate([lab[:, None].astype(np.float64), z], 1)


def smooth(lz, seed):
    lab, z = lz[:, 0].astype(int), lz[:, 1:]
    means = np.stack([z[lab == j].mean(0) for j in np.unique(lab)])
    return 0.5 * z + 0.5 * means[np.searchsorted(np.unique(lab), lab)]


def to_counts(z, seed):
    rate = np.exp(np.clip(z, -5, 5) * 0.3)
    return np.random.default_rng(seed + 2).poisson(rate).astype(np.int32)


def pipeline(project_dtype=np.float64) -> list[Step]:
    return [("normalise", normalise),
            ("project", lambda x, s: project(x, s, project_dtype)),
            ("cluster", cluster), ("smooth", smooth), ("to_counts", to_counts)]


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    x0 = rng.poisson(rng.gamma(1.0, 2.0, 40), (400, 40)).astype(np.float64) + 1
    out = {"seed": seed}
    with tempfile.TemporaryDirectory() as tmp:
        store = pathlib.Path(tmp) / "record"
        rec = record(pipeline(), x0, seed, store)
        same = replay_stepwise(pipeline(), seed, store, rec)
        out["unchanged_pipeline_first_divergence"] = first_divergence(same)
        changed = pipeline(project_dtype=np.float32)       # simulated library / precision change
        sw = replay_stepwise(changed, seed, store, rec)
        e2e = replay_end_to_end(changed, seed, store, rec)
    fmt = lambda rep: [{"name": r["name"], "reproduces": r["reproduces"],
                        "max_abs_diff": None if r["max_abs_diff"] is None else float(f"{r['max_abs_diff']:.3g}")}
                       for r in rep]
    out["changed_step"] = "project (float32 instead of float64)"
    out["stepwise"] = {"first_divergence": first_divergence(sw),
                       "divergent_steps": [r["name"] for r in sw if not r["reproduces"]], "steps": fmt(sw)}
    out["end_to_end"] = {"first_divergence": first_divergence(e2e),
                         "divergent_steps": [r["name"] for r in e2e if not r["reproduces"]], "steps": fmt(e2e)}
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
