"""Canonical config hashing: same settings give the same run id, any real change gives a new one.

Run ids derived from ``hash(str(config))`` or ``json.dumps(config)`` change when
keys are reordered, when a NumPy scalar sneaks in (or json.dumps needs
``default=str``), when 25000 becomes 25000.0, or when a log path or worker
count changes. (A tuple and a list already serialise identically under
json.dumps; the canonical form keeps that.) This tool canonicalises a config before hashing:
sorted keys, tuples as lists, NumPy scalars and arrays as Python values,
-0.0 as 0.0, integral floats as ints (optional), NaN/inf rejected, and a
declared list of non-semantic keys (log paths, verbosity, worker count)
removed. Floats are kept at full repr precision, so 0.1+0.2 and 0.3 differ.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math

import numpy as np

DEFAULT_IGNORE = ("verbose", "log_dir", "progress_bar", "n_workers", "notes")


def canonicalize(obj, ignore=DEFAULT_IGNORE, integral_floats_as_int: bool = True, _path: str = "$"):
    if isinstance(obj, dict):
        out = {}
        for k in obj:
            if not isinstance(k, str):
                raise TypeError(f"{_path}: non-string key {k!r}")
            if k in ignore:
                continue
            out[k] = canonicalize(obj[k], ignore, integral_floats_as_int, f"{_path}.{k}")
        return dict(sorted(out.items()))
    if isinstance(obj, (list, tuple)):
        return [canonicalize(v, ignore, integral_floats_as_int, f"{_path}[{i}]") for i, v in enumerate(obj)]
    if isinstance(obj, np.ndarray):
        return canonicalize(obj.tolist(), ignore, integral_floats_as_int, _path)
    if isinstance(obj, (set, frozenset)):
        return sorted(canonicalize(v, ignore, integral_floats_as_int, _path) for v in obj)
    if isinstance(obj, np.generic):
        obj = obj.item()
    if isinstance(obj, bool) or obj is None or isinstance(obj, str):
        return obj
    if isinstance(obj, int):
        return obj
    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise ValueError(f"{_path}: non-finite float {obj!r}")
        if obj == 0.0:
            return 0
        if integral_floats_as_int and obj.is_integer() and abs(obj) < 2 ** 53:
            return int(obj)
        return obj
    raise TypeError(f"{_path}: unsupported type {type(obj).__name__}")


def config_hash(cfg, **kw) -> str:
    c = canonicalize(cfg, **kw)
    return hashlib.sha256(json.dumps(c, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def run_id(cfg, n: int = 12, **kw) -> str:
    return config_hash(cfg, **kw)[:n]


def naive_hash(cfg) -> str:
    return hashlib.sha256(json.dumps(cfg, default=str).encode()).hexdigest()


def _shuffle_keys(obj, rng):
    if isinstance(obj, dict):
        keys = list(obj)
        rng.shuffle(keys)
        return {k: _shuffle_keys(obj[k], rng) for k in keys}
    if isinstance(obj, list):
        return [_shuffle_keys(v, rng) for v in obj]
    return obj


def base_config(rng) -> dict:
    return {
        "task": "embryo_interp",
        "seed": int(rng.integers(0, 1000)),
        "model": {"n_components": 30, "alpha": round(float(rng.uniform(0.1, 0.9)), 3),
                  "stages": ["E7.5", "E8.0"], "weights": [0.5, 0.5]},
        "sampling": {"n_cells": 25000, "depth_scale": 1.0},
        "verbose": False, "log_dir": "logs/run_a", "n_workers": 4,
    }


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    cfg = base_config(rng)
    variants = {
        "keys_reordered": _shuffle_keys(copy.deepcopy(cfg), rng),
        "tuple_instead_of_list": {**cfg, "model": {**cfg["model"], "stages": ("E7.5", "E8.0")}},
        "numpy_scalars": {**cfg, "seed": np.int64(cfg["seed"]), "sampling": {**cfg["sampling"], "depth_scale": np.float64(1.0)}},
        "integral_float": {**cfg, "sampling": {**cfg["sampling"], "n_cells": 25000.0}},
        "ignored_keys_changed": {**cfg, "verbose": True, "log_dir": "logs/run_b", "n_workers": 16},
        "alpha_changed_in_last_digit": {**cfg, "model": {**cfg["model"], "alpha": cfg["model"]["alpha"] + 1e-12}},
        "weights_changed": {**cfg, "model": {**cfg["model"], "weights": [0.6, 0.4]}},
        "stage_order_swapped": {**cfg, "model": {**cfg["model"], "stages": ["E8.0", "E7.5"]}},
    }
    ref_c, ref_n = config_hash(cfg), naive_hash({k: v for k, v in cfg.items()})
    table = {}
    for name, v in variants.items():
        try:
            nh = naive_hash(v) == ref_n
        except TypeError:
            nh = None
        table[name] = {"canonical_same": config_hash(v) == ref_c, "naive_same": nh}
    try:
        config_hash({**cfg, "alpha": float("nan")}); nan_rejected = False
    except ValueError:
        nan_rejected = True
    float_repr_kept = config_hash({"w": 0.1 + 0.2}) != config_hash({"w": 0.3})
    return {"seed": seed, "run_id": run_id(cfg), "same_hash_as_base": table, "nan_rejected": nan_rejected,
            "full_float_precision_kept(0.1+0.2 != 0.3)": float_repr_kept,
            "note": "semantic changes (alpha, weights, stage order) must change the hash; "
                    "representation changes and ignored keys must not"}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
