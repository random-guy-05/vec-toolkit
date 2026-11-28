"""Methods Kit 158. Differential co-expression between two cell types."""

import argparse
import json

import numpy as np


from math import erfc, sqrt


def adjusted_pvalues(p):
    order = np.argsort(p)
    ranked = p[order] * len(p) / np.arange(1, len(p) + 1)
    adjusted = np.empty(len(p))
    adjusted[order] = np.minimum.accumulate(np.minimum(ranked, 1)[::-1])[::-1]
    return adjusted


def compare(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.ndim != 2 or b.ndim != 2 or a.shape[1] != b.shape[1] or a.shape[1] < 2 or min(len(a), len(b)) <= 3:
        raise ValueError("use matching feature columns and at least four rows per group")
    if np.any(a.std(0) == 0) or np.any(b.std(0) == 0):
        raise ValueError("remove constant features first")
    idx = np.triu_indices(a.shape[1], 1)
    corr_a, corr_b = (np.corrcoef(x, rowvar=False)[idx] for x in (a, b))
    bound = 1 - 1e-12
    difference = np.arctanh(np.clip(corr_a, -bound, bound)) - np.arctanh(np.clip(corr_b, -bound, bound))
    z = difference / sqrt(1 / (len(a) - 3) + 1 / (len(b) - 3))
    p = np.array([erfc(abs(v) / sqrt(2)) for v in z])
    return np.column_stack(idx), corr_a, corr_b, z, adjusted_pvalues(p)


def simulate(seed):
    rng = np.random.default_rng(seed)
    a, b = rng.normal(size=(2, 120, 8))
    a[:, 1] += 2 * a[:, 0]
    b[:, 1] -= 2 * b[:, 0]
    return a, b


def run_demo(seed):
    pairs, a, b, z, q = compare(*simulate(seed))
    order = np.argsort(q)[:3]
    return {"strongest_pairs": [{"pair": pairs[i].tolist(), "group_a": round(float(a[i]), 3),
                                  "group_b": round(float(b[i]), 3), "z": round(float(z[i]), 3),
                                  "adjusted_p": float(f"{q[i]:.3g}")} for i in order]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
