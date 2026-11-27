"""Environment fingerprint plus a numeric behaviour probe, with a comparison policy.

Records the facts that can change output bytes (interpreter, NumPy, BLAS,
CPU architecture, SIMD dispatch, thread-count variables, hash seed) without
recording anything identifying (no hostname, user name or paths). A second,
behavioural fingerprint runs a fixed set of numerically sensitive operations
and hashes the exact result bytes: two machines that agree on it are likely
to reproduce float outputs bit-for-bit, whatever their version strings say.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import sys

import numpy as np

THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "PYTHONHASHSEED")

# key -> how a difference is treated by compare()
POLICY = {
    "python.version": "breaks_bytes_possible",
    "python.implementation": "breaks_bytes_possible",
    "numpy.version": "breaks_bytes_possible",
    "numpy.blas": "floats_may_change",
    "numpy.lapack": "floats_may_change",
    "numpy.simd_found": "floats_may_change",
    "platform.machine": "floats_may_change",
    "platform.system": "benign",
    "sys.byteorder": "breaks_bytes_possible",
    "float.epsilon": "breaks_bytes_possible",
    "cpu_count": "benign",
}
for _v in THREAD_VARS:
    POLICY["env." + _v] = "breaks_bytes_possible" if _v == "PYTHONHASHSEED" else "floats_may_change"
SEVERITY = {"benign": 0, "floats_may_change": 1, "breaks_bytes_possible": 2}


def _numpy_build() -> dict:
    out = {"blas": "unknown", "lapack": "unknown", "simd_found": []}
    try:
        cfg = np.show_config(mode="dicts")
        deps = cfg.get("Build Dependencies", {})
        for k in ("blas", "lapack"):
            d = deps.get(k, {})
            out[k] = f"{d.get('name', 'unknown')}:{d.get('version', 'unknown')}"
        out["simd_found"] = sorted(cfg.get("SIMD Extensions", {}).get("found", []))
    except Exception:  # older NumPy: keep the unknowns
        pass
    return out


def collect_fingerprint() -> dict:
    """Flat dict of non-identifying environment facts (strings / ints / lists)."""
    b = _numpy_build()
    fp = {
        "python.version": platform.python_version(),
        "python.implementation": platform.python_implementation(),
        "numpy.version": np.__version__,
        "numpy.blas": b["blas"],
        "numpy.lapack": b["lapack"],
        "numpy.simd_found": b["simd_found"],
        "platform.system": platform.system(),
        "platform.machine": platform.machine(),
        "sys.byteorder": sys.byteorder,
        "float.epsilon": repr(sys.float_info.epsilon),
        "cpu_count": os.cpu_count() or 0,
    }
    for v in THREAD_VARS:
        fp["env." + v] = os.environ.get(v, "<unset>")
    return fp


def digest(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def numeric_probe(seed: int = 0) -> dict:
    """Hash the exact bytes of operations whose results depend on BLAS/SIMD/libm."""
    rng = np.random.default_rng(seed)
    a32 = rng.standard_normal((257, 129)).astype(np.float32)
    a64 = a32.astype(np.float64)
    x = rng.standard_normal(100_003).astype(np.float32)
    ops = {
        "matmul_f32": (a32 @ a32.T),
        "matmul_f64": (a64 @ a64.T),
        "sum_f32": np.array(x.sum()),
        "exp_log_f32": np.log1p(np.exp(x[:4096] * 3)),
        "sin_f64": np.sin(a64[:, 0] * 1e3),
        "eigvalsh_f64": np.linalg.eigvalsh(a64.T @ a64),
    }
    per_op = {k: hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest() for k, v in ops.items()}
    return {"per_op": per_op, "digest": digest(per_op)}


def compare(ref: dict, other: dict) -> dict:
    """Classify differing keys; worst class gives the verdict."""
    diffs = []
    for k in sorted(set(ref) | set(other)):
        if ref.get(k) != other.get(k):
            diffs.append({"key": k, "class": POLICY.get(k, "floats_may_change")})
    worst = max((SEVERITY[d["class"]] for d in diffs), default=-1)
    verdict = {-1: "identical", 0: "benign_differences", 1: "floats_may_change",
               2: "bytes_may_change"}[worst]
    return {"verdict": verdict, "differences": diffs}


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    live = collect_fingerprint()
    probe1, probe2 = numeric_probe(seed), numeric_probe(seed)
    # Synthetic "other machines": start from a fixed synthetic reference so the
    # demo output does not depend on this computer.
    ref = {k: (v if not isinstance(v, str) else f"ref-{k}") for k, v in live.items()}
    ref["numpy.simd_found"] = ["SIMD_A", "SIMD_B"]
    ref["cpu_count"] = 8
    variants = {}
    scenarios = [
        ("more_cores", {"cpu_count": 8 + int(rng.integers(1, 9))}),
        ("thread_env_set", {"env.OMP_NUM_THREADS": str(int(rng.integers(1, 5)))}),
        ("other_blas", {"numpy.blas": "other-blas:x.y"}),
        ("numpy_upgrade", {"numpy.version": "ref-numpy.version+1"}),
        ("hash_seed_fixed", {"env.PYTHONHASHSEED": "0"}),
    ]
    for name, change in scenarios:
        o = copy.deepcopy(ref); o.update(change)
        c = compare(ref, o)
        variants[name] = {"verdict": c["verdict"], "keys": [d["key"] for d in c["differences"]]}
    return {
        "seed": seed,
        "live_fingerprint_fields": sorted(live),
        "live_fingerprint_has_identifying_fields": any(
            k in live for k in ("hostname", "user", "home", "cwd")),
        "live_digest_hex_chars": len(digest(live)),
        "probe_ops": sorted(probe1["per_op"]),
        "probe_repeatable_in_process": probe1["digest"] == probe2["digest"],
        "probe_seed_sensitive": numeric_probe(seed + 1)["digest"] != probe1["digest"],
        "synthetic_comparisons": variants,
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--show-live", action="store_true",
                    help="print this machine's fingerprint and probe digest instead of the demo")
    args = ap.parse_args(argv)
    if args.show_live:
        out = {"fingerprint": collect_fingerprint(), "probe_digest": numeric_probe(args.seed)["digest"]}
    else:
        out = demo(args.seed)
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
