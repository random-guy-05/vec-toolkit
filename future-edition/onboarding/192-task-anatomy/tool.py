"""Toolkit 192: anatomy of the three task types on toy data - what you get, what you predict.

Builds tiny synthetic stand-ins for the three task families (temporal scRNA,
3D spatial, perturbation), prints what is given and what is asked with array
shapes, classifies each target as interpolation, extrapolation or perturbation
transfer, and proposes local split shapes that mimic the target's situation
using only training stages. Stage values, panel sizes and cell counts here are
invented; the real ones are on the official site.
"""
import argparse
import json

import numpy as np


def classify_target(train_stages, target):
    """Return dict(kind, horizon, bracket) for a temporal target."""
    tr = sorted(float(s) for s in train_stages)
    t = float(target)
    if t in tr:
        return {"kind": "seen_stage", "horizon": 0.0, "bracket": [t, t]}
    if tr[0] < t < tr[-1]:
        lo = max(s for s in tr if s < t)
        hi = min(s for s in tr if s > t)
        return {"kind": "interpolation", "horizon": min(t - lo, hi - t), "bracket": [lo, hi]}
    if t > tr[-1]:
        return {"kind": "extrapolation_forward", "horizon": t - tr[-1], "bracket": [tr[-1], None]}
    return {"kind": "extrapolation_backward", "horizon": tr[0] - t, "bracket": [None, tr[0]]}


def mimic_splits(train_stages, target):
    """Local splits (train subset, held-out stage) of the same kind as the target.

    Interpolation: hold out each interior training stage.
    Forward extrapolation: hold out the last stage (and the last two, if possible).
    Backward extrapolation: hold out the first stage.
    Each split reports its own horizon so you can compare it with the target's.
    """
    tr = sorted(float(s) for s in train_stages)
    kind = classify_target(tr, target)["kind"]
    splits = []
    if kind == "interpolation":
        for s in tr[1:-1]:
            rest = [x for x in tr if x != s]
            splits.append({"train": rest, "held_out": s, "horizon": classify_target(rest, s)["horizon"]})
    elif kind == "extrapolation_forward":
        for k in (1, 2):
            if len(tr) - k >= 2:
                rest = tr[: len(tr) - k]
                splits.append({"train": rest, "held_out": tr[len(tr) - k],
                               "horizon": classify_target(rest, tr[len(tr) - k])["horizon"]})
    elif kind == "extrapolation_backward":
        rest = tr[1:]
        if len(rest) >= 2:
            splits.append({"train": rest, "held_out": tr[0], "horizon": classify_target(rest, tr[0])["horizon"]})
    return splits


def toy_tasks(rng):
    g_sc, g_sp = 300, 50
    def counts(n, g):
        return rng.poisson(0.5, (n, g))

    def shp(a):
        return " x ".join(str(v) for v in a)
    t1 = {"family": "temporal scRNA (T1-like)",
          "given": {f"E{s}": {"X": shp(counts(int(rng.integers(300, 600)), g_sc).shape)} for s in (7.0, 7.5, 8.0)},
          "asked": {"stage": 8.5, "output": "cells x genes counts, same gene order as training"}}
    t2 = {"family": "3D spatial (T2-like)",
          "given": {f"E{s}": {"X": shp((n, g_sp)), "xyz": shp((n, 3))}
                    for s, n in ((7.0, 800), (7.5, 900), (8.0, 1000))},
          "asked": {"stage": 7.75, "output": "cells x panel genes + cells x 3 coordinates"}}
    t3 = {"family": "perturbation (T3-like)",
          "given": {"control": {"X": shp((700, g_sc))}, "knockout_A": {"X": shp((650, g_sc))}},
          "asked": {"condition": "knockout_B", "output": "cells x genes counts for the unseen knockout"}}
    return [t1, t2, t3]


def stage_of(key):
    return float(key[1:])


def run(seed):
    rng = np.random.default_rng(seed)
    out = []
    for task in toy_tasks(rng):
        entry = dict(task)
        if "stage" in task["asked"]:
            stages = [stage_of(k) for k in task["given"]]
            entry["classification"] = classify_target(stages, task["asked"]["stage"])
            entry["mimic_local_splits"] = mimic_splits(stages, task["asked"]["stage"])
        else:
            entry["classification"] = {"kind": "perturbation_transfer",
                                       "note": "no held-out perturbation exists locally; one "
                                               "honest proxy is to predict knockout_A from control "
                                               "alone and compare with the real knockout_A"}
        out.append(entry)
    return {"seed": seed, "tasks": out,
            "reminder": "real stages, panels, cell limits and formats: see the official site"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
