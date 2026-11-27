"""Content-addressed result cache keyed by code, config and input bytes.

Caching expensive steps (an OT solve, a large kNN graph) saves hours, but a
cache keyed only by argument names returns stale results after the code or
an input file changes, and the stale result then ends up in a submission.
This cache keys each entry on the SHA-256 of (function bytecode and
constants, canonical config JSON, dtype/shape/bytes of every input array),
writes entries atomically, stores each entry's own content hash, and
re-verifies it on read so a corrupted file is recomputed, not trusted.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import pathlib
import tempfile
import types

import numpy as np


def _code_digest(code: types.CodeType, h) -> None:
    h.update(code.co_code)
    h.update(repr(code.co_names).encode())
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            _code_digest(c, h)
        elif isinstance(c, frozenset):  # e.g. `x in {"a", "b"}`; repr order follows string hashing
            h.update(repr(sorted(c, key=repr)).encode())
        else:
            h.update(repr(c).encode())


def function_digest(fn) -> str:
    """Bytecode + names + constants (recursively). Changes when the function body
    changes; does not see globals or closures it reads (see Limits)."""
    h = hashlib.sha256()
    h.update(fn.__qualname__.encode())
    _code_digest(fn.__code__, h)
    return h.hexdigest()


def array_digest(a: np.ndarray) -> str:
    a = np.ascontiguousarray(a)
    h = hashlib.sha256()
    h.update(f"{a.dtype.str}|{a.shape}|".encode())
    h.update(a.tobytes())
    return h.hexdigest()


class ContentCache:
    def __init__(self, root):
        self.root = pathlib.Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self.stats = {"hits": 0, "misses": 0, "corrupt_recomputed": 0}

    def key(self, fn, arrays: dict, config: dict) -> str:
        parts = {"fn": function_digest(fn),
                 "config": json.dumps(config, sort_keys=True, separators=(",", ":"), allow_nan=False),
                 "arrays": {k: array_digest(v) for k, v in sorted(arrays.items())}}
        return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()

    def _path(self, key: str) -> pathlib.Path:
        return self.root / key[:2] / f"{key}.npy"

    def get_or_compute(self, fn, arrays: dict, config: dict) -> np.ndarray:
        key = self.key(fn, arrays, config)
        p = self._path(key)
        side = p.with_suffix(".sha256")
        if p.exists() and side.exists():
            data = p.read_bytes()
            if hashlib.sha256(data).hexdigest() == side.read_text().strip():
                self.stats["hits"] += 1
                return np.load(io.BytesIO(data), allow_pickle=False)
            self.stats["corrupt_recomputed"] += 1
        self.stats["misses"] += 1
        result = np.asarray(fn(**arrays, **config))
        buf = io.BytesIO(); np.save(buf, result, allow_pickle=False)
        data = buf.getvalue()
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_bytes(data); os.replace(tmp, p)
        side.write_text(hashlib.sha256(data).hexdigest())
        return result


class NaiveCache:
    """Anti-pattern for comparison: keyed by function name and config only."""

    def __init__(self):
        self.store, self.stats = {}, {"hits": 0, "misses": 0}

    def get_or_compute(self, fn, arrays, config):
        key = (fn.__name__, json.dumps(config, sort_keys=True))
        if key in self.store:
            self.stats["hits"] += 1
            return self.store[key]
        self.stats["misses"] += 1
        self.store[key] = np.asarray(fn(**arrays, **config))
        return self.store[key]


# two versions of the "same" step, as after an edit
def smooth_v1(expr, coords, k):
    d = ((coords[:, None, :] - coords[None, :, :]) ** 2).sum(-1)
    nn = np.argsort(d, axis=1, kind="stable")[:, :k]
    return expr[nn].mean(1)


def smooth_v2(expr, coords, k):  # edited: neighbours now exclude the cell itself
    d = ((coords[:, None, :] - coords[None, :, :]) ** 2).sum(-1)
    nn = np.argsort(d, axis=1, kind="stable")[:, 1:k + 1]
    return expr[nn].mean(1)


smooth_v2.__qualname__ = smooth_v2.__name__ = "smooth_v1"   # same name, new body


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    expr = rng.poisson(2.0, (150, 12)).astype(np.float32)
    coords = rng.normal(size=(150, 3)).astype(np.float32)
    events = []
    with tempfile.TemporaryDirectory() as tmp:
        cc, nc = ContentCache(pathlib.Path(tmp) / "cache"), NaiveCache()

        def step(label, fn, arrays, cfg):
            a = cc.get_or_compute(fn, arrays, cfg)
            b = nc.get_or_compute(fn, arrays, cfg)
            truth = np.asarray(fn(**arrays, **cfg))
            events.append({"step": label, "content_cache_correct": bool(np.array_equal(a, truth)),
                           "naive_cache_correct": bool(np.array_equal(b, truth))})

        base = {"expr": expr, "coords": coords}
        step("first_call", smooth_v1, base, {"k": 8})
        step("repeat_call", smooth_v1, base, {"k": 8})
        expr2 = expr.copy(); expr2[0, 0] += 1
        step("input_changed", smooth_v1, {"expr": expr2, "coords": coords}, {"k": 8})
        step("config_changed", smooth_v1, base, {"k": 9})
        step("code_changed_same_name", smooth_v2, base, {"k": 8})
        # corrupt the stored entry for (v1, base, k=8)
        p = cc._path(cc.key(smooth_v1, base, {"k": 8}))
        b = bytearray(p.read_bytes()); b[-1] ^= 0xFF; p.write_bytes(bytes(b))
        step("after_corruption", smooth_v1, base, {"k": 8})
        stats = dict(cc.stats)
    return {"seed": seed, "events": events, "content_cache_stats": stats, "naive_cache_stats": nc.stats,
            "function_digests_differ": function_digest(smooth_v1) != function_digest(smooth_v2)}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
