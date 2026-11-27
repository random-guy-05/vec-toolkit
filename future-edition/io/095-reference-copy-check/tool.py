"""Check whether predicted cells are copies or near-copies of cells from a reference set.

Use it to confirm a pipeline never ingested a data source it must not use (for example a
source the rules exclude, or a held-out split of your own validation), or to measure how
much of a resampling baseline is verbatim training cells. Exact copies are found by
fingerprinting rounded expression rows; near-copies by the nearest-neighbour distance to the
reference relative to the reference's own nearest-neighbour spacing. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def row_fingerprints(X, decimals=3):
    """One bytes key per row of rounded float32 values (stable across float64/float32 storage)."""
    R = np.round(np.asarray(X, dtype=np.float64), decimals).astype(np.float32) + np.float32(0.0)  # -0 -> +0
    R = np.ascontiguousarray(R)
    return [R[i].tobytes() for i in range(len(R))]


def nn_dist(Q, R, exclude_self=False, chunk=512):
    Q = np.asarray(Q, dtype=np.float64); R = np.asarray(R, dtype=np.float64)
    rq, rr = (Q * Q).sum(1), (R * R).sum(1)
    out = np.empty(len(Q))
    for s in range(0, len(Q), chunk):
        d2 = rq[s:s + chunk, None] - 2 * Q[s:s + chunk] @ R.T + rr[None, :]
        if exclude_self:
            d2[np.arange(d2.shape[0]), np.arange(s, s + d2.shape[0])] = np.inf
        out[s:s + chunk] = np.sqrt(np.maximum(d2.min(1), 0))
    return out


def copy_check(pred, ref, *, decimals=3, near_factor=0.25, exact_rel_tol=1e-4, rng=0):
    """Return summary + per-cell flags.

    exact: rounded-row fingerprint match, or NN distance <= exact_rel_tol * scale (catches
           copies whose float32 storage moved a value across a rounding boundary).
    near:  NN distance < near_factor * scale, not exact. scale = median ref-ref NN distance.
    baseline_near_frac: the same near statistic for one random half of the reference against
           the other half, i.e. how often independent cells from that biology look "near".
    """
    keys = set(row_fingerprints(ref, decimals))
    hashed = np.array([k in keys for k in row_fingerprints(pred, decimals)])
    d_pr = nn_dist(pred, ref)
    scale = float(np.median(nn_dist(ref, ref, exclude_self=True)))
    exact = hashed | (d_pr <= exact_rel_tol * scale)
    near = (d_pr < near_factor * scale) & ~exact
    half = np.random.default_rng(rng).permutation(len(ref))
    R1, R2 = ref[half[: len(ref) // 2]], ref[half[len(ref) // 2:]]
    s2 = float(np.median(nn_dist(R2, R2, exclude_self=True)))
    d12 = nn_dist(R1, R2)
    base = float(((d12 < near_factor * s2) & (d12 > exact_rel_tol * s2)).mean())
    return {"n_pred": len(pred), "n_ref": len(ref), "ref_nn_median": scale,
            "exact_copy_frac": float(exact.mean()), "exact_by_hash_frac": float(hashed.mean()),
            "near_copy_frac": float(near.mean()), "baseline_near_frac": base,
            "near_copy_excess": float(near.mean()) - base,
            "pred_to_ref_nn_quantiles": [float(q) for q in np.quantile(d_pr / scale, [0.01, 0.05, 0.5])],
            "flags": {"exact": np.flatnonzero(exact), "near": np.flatnonzero(near)}}


def make_sources(rng, n_ref=2000, n_allowed=2000, g=40):
    """Two independent samples (allowed source A, reference B) from the same biology."""
    W = rng.normal(size=(5, g))
    def draw(n):
        Z = rng.normal(size=(n, 5)) + rng.choice(4, n)[:, None] * 0.8
        return np.log1p(np.exp(Z @ W / 2))
    return draw(n_allowed), draw(n_ref)


def build_prediction(rng, A, B, n=1500, f_exact=0.10, f_near=0.05, near_sd=0.01):
    k_e, k_n = int(n * f_exact), int(n * f_near)
    base = A[rng.integers(0, len(A), n - k_e - k_n)]
    base = base + rng.normal(0, 0.3, base.shape)                    # generative model output from A
    ex = B[rng.choice(len(B), k_e, replace=False)].astype(np.float32)  # verbatim copies (saved as float32)
    nr = B[rng.choice(len(B), k_n, replace=False)] + rng.normal(0, near_sd, (k_n, B.shape[1]))
    P = np.vstack([base, ex, nr])
    perm = rng.permutation(n)
    truth = np.array([0] * len(base) + [1] * k_e + [2] * k_n)[perm]
    return P[perm], truth


def _j(o):
    if isinstance(o, dict):
        return {str(k): _j(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_j(v) for v in o]
    if isinstance(o, np.ndarray):
        return _j(o.tolist())
    if isinstance(o, np.generic):
        o = o.item()
    if isinstance(o, float):
        return float(f"{o:.6g}") if math.isfinite(o) else None
    return o


def run(seed=7):
    rng = np.random.default_rng(seed)
    A, B = make_sources(rng)
    P, truth = build_prediction(rng, A, B)
    r = copy_check(P, B)
    clean = copy_check(P[truth == 0], B)
    flags = r.pop("flags"); clean.pop("flags")
    ex, nr = flags["exact"], flags["near"]
    return _j({"seed": seed, "injected": {"exact": 0.10, "near": 0.05},
               "check": r,
               "exact_flags_precision": float((truth[ex] == 1).mean()) if len(ex) else None,
               "near_flags_precision": float((truth[nr] == 2).mean()) if len(nr) else None,
               "clean_subset": clean})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
