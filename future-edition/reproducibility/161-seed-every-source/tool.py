"""Seed every source of randomness, including Python's per-process string-hash order.

A pipeline can seed NumPy and still produce a different file in every fresh
process: iterating over a ``set`` of strings (for example gene names) follows
Python's string hash, which is randomised per process unless PYTHONHASHSEED is
fixed before the interpreter starts. This tool runs the same small pipeline in
fresh child interpreters under different hash seeds and reports which variants
of the pipeline are reproducible.

Only the current Python executable is launched, with a minimal environment and
an empty temporary working directory. Nothing outside that directory is read.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import subprocess
import sys
import tempfile

import numpy as np

# The child program builds a synthetic gene panel from a fixed seed, then picks
# a "top-k" gene subset four different ways. It prints one JSON object of
# SHA-256 digests (one per variant).
CHILD_CODE = r'''
import hashlib, json, sys
import numpy as np
seed = int(sys.argv[1]); k = int(sys.argv[2]); n_genes = int(sys.argv[3])
rng = np.random.default_rng(seed)
names = ["G%04d_%s" % (i, "".join(rng.choice(list("ACGTXYZ"), 5))) for i in range(n_genes)]
mean = {g: 1.0 for g in names}           # all tied: selection order decides
panel = set(names)
def dig(obj):
    return hashlib.sha256(json.dumps(obj).encode()).hexdigest()
out = {}
# 1. iterate the set directly (order depends on PYTHONHASHSEED)
out["set_iteration"] = dig([g for g in panel][:k])
# 2. sort before use (order independent of hashing)
out["sorted_iteration"] = dig(sorted(panel)[:k])
# 3. tie-broken ranking over a set: max by value only, ties fall back to set order
out["ranked_from_set"] = dig(sorted(panel, key=lambda g: -mean[g])[:k])
# 4. ranking with an explicit secondary key
out["ranked_with_tiebreak"] = dig(sorted(panel, key=lambda g: (-mean[g], g))[:k])
# 5. unseeded NumPy generator
out["numpy_unseeded"] = dig(np.random.default_rng().integers(0, 10**9, 4).tolist())
# 6. seeded NumPy generator
out["numpy_seeded"] = dig(np.random.default_rng(seed).integers(0, 10**9, 4).tolist())
print(json.dumps(out))
'''


def seed_everything(seed: int) -> np.random.Generator:
    """Seed the in-process generators and return a NumPy Generator.

    PYTHONHASHSEED cannot be changed from inside a running interpreter; it must
    be set in the environment of the process that runs the pipeline. Use
    ``hash_seed_is_fixed()`` to check it at start-up.
    """
    random.seed(seed)
    return np.random.default_rng(seed)


def hash_seed_is_fixed() -> bool:
    """True when this interpreter was started with a fixed integer PYTHONHASHSEED."""
    v = os.environ.get("PYTHONHASHSEED", "")
    return v.isdigit()


def run_child(seed: int, hash_seed: int, workdir: str, k: int = 8, n_genes: int = 40) -> dict:
    """Run CHILD_CODE in a fresh interpreter with a given PYTHONHASHSEED."""
    env = {"PYTHONHASHSEED": str(hash_seed), "PATH": os.environ.get("PATH", "")}
    proc = subprocess.run(
        [sys.executable, "-s", "-c", CHILD_CODE, str(seed), str(k), str(n_genes)],
        cwd=workdir, env=env, capture_output=True, text=True, timeout=60, check=True,
    )
    return json.loads(proc.stdout)


def reproducibility_table(runs: list[dict]) -> dict:
    """For each variant: number of distinct digests across runs and a verdict."""
    out = {}
    for key in runs[0]:
        distinct = len({r[key] for r in runs})
        out[key] = {"distinct_outputs": distinct, "reproducible": distinct == 1}
    return out


def demo(seed: int = 7, n_runs: int = 4) -> dict:
    rng = np.random.default_rng(seed)
    hash_seeds = [int(h) for h in rng.choice(10**6, size=n_runs, replace=False)]
    with tempfile.TemporaryDirectory() as tmp:
        runs = [run_child(seed, h, tmp) for h in hash_seeds]
        # Same hash seed twice: everything except the unseeded generator repeats.
        repeat = [run_child(seed, hash_seeds[0], tmp) for _ in range(2)]
    table = reproducibility_table(runs)
    same_hash = reproducibility_table(repeat)
    return {
        "seed": seed,
        "child_processes": n_runs,
        "hash_seeds_used": hash_seeds,
        "across_hash_seeds": table,
        "same_hash_seed_twice": {k: v["reproducible"] for k, v in same_hash.items()},
        "lesson": "seed NumPy AND sort (or tie-break) anything iterated from a set of strings; "
                  "set PYTHONHASHSEED in the launcher if hash order is unavoidable",
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
