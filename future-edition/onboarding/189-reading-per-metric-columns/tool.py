"""Toolkit 189: reading per-metric leaderboard columns - which defect moves which column.

A leaderboard row usually shows several metric families (expression
distribution, composition, spatial organisation, differential expression).
This tool plants one known defect at a time in a synthetic spatial prediction
and measures how far each TOY metric moves, in units of its own seed-to-seed
noise (z). The resulting "fingerprint" table teaches how to read a per-metric
profile: a spatial shuffle moves only the spatial column, a composition error
also moves the expression and DE columns, and a wrong DE direction moves the
expression column too. The four toy metrics are simple stand-ins, not the official ones
(see veckit for the official definitions).
"""
import argparse
import json

import numpy as np

N_TYPES = 3
N_GENES = 30


def _r(x, d=3):
    return float(round(float(x), d))


def make_world(seed):
    rng = np.random.default_rng(seed)
    base = rng.normal(0.0, 1.0, (N_TYPES, N_GENES)) + 1.0
    for t in range(N_TYPES):  # strong markers keep cell types separable
        base[t, t * 5:(t + 1) * 5] += 2.5
    change = rng.choice([-1.0, 1.0], N_GENES) * rng.uniform(0.6, 1.0, N_GENES)
    return {"base": base, "change": change}


def sample(rng, world, n=800, change_sign=1.0, comp=(0.4, 0.35, 0.25)):
    """Cells in a 100^3 box; type set by x-band so types form spatial domains."""
    comp = np.asarray(comp, float) / np.sum(comp)
    labels = rng.choice(N_TYPES, n, p=comp)
    edges = np.array([0, 40, 75, 100.0])
    x = rng.uniform(edges[labels], edges[labels + 1])
    xyz = np.column_stack([x, rng.uniform(0, 100, (n, 2))])
    logmu = world["base"][labels] + change_sign * world["change"]
    X = rng.poisson(np.exp(logmu)).astype(float)
    return {"X": X, "xyz": xyz, "labels": labels}


# ---- toy metrics: all are distances (larger = worse) -----------------------

def _assign(X, centroids):
    L = np.log1p(X)
    d = ((L[:, None, :] - centroids[None]) ** 2).sum(2)
    return np.argmin(d, 1)


def _homophily(xyz, lab, k=10):
    D = ((xyz[:, None, :] - xyz[None]) ** 2).sum(2)
    np.fill_diagonal(D, np.inf)
    nn = np.argpartition(D, k, axis=1)[:, :k]
    return float((lab[nn] == lab[:, None]).mean())


def _w1(a, b, q=np.linspace(0.01, 0.99, 50)):
    return float(np.mean(np.abs(np.quantile(a, q) - np.quantile(b, q))))


def toy_metrics(pred, truth, ref, centroids):
    lp, lt = _assign(pred["X"], centroids), _assign(truth["X"], centroids)
    fp = np.bincount(lp, minlength=N_TYPES) / lp.size
    ft = np.bincount(lt, minlength=N_TYPES) / lt.size
    Lp, Lt, Lr = np.log1p(pred["X"]), np.log1p(truth["X"]), np.log1p(ref["X"])
    dp, dt = Lp.mean(0) - Lr.mean(0), Lt.mean(0) - Lr.mean(0)
    return {
        "expression": float(np.mean([_w1(Lp[:, g], Lt[:, g]) for g in range(N_GENES)])),
        "composition": float(0.5 * np.abs(fp - ft).sum()),
        "spatial": abs(_homophily(pred["xyz"], lp) - _homophily(truth["xyz"], lt)),
        "de_direction": float(1.0 - np.corrcoef(dp, dt)[0, 1]),
    }


# ---- defects ---------------------------------------------------------------

def defect_prediction(rng, world, defect):
    if defect == "clean":
        return sample(rng, world)
    if defect == "shuffled_space":
        p = sample(rng, world)
        p["xyz"] = p["xyz"][rng.permutation(len(p["xyz"]))]
        return p
    if defect == "wrong_composition":
        return sample(rng, world, comp=(0.2, 0.35, 0.45))
    if defect == "mean_collapse":
        p = sample(rng, world)
        for t in range(N_TYPES):
            m = p["labels"] == t
            p["X"][m] = p["X"][m].mean(0)
        return p
    if defect == "de_flipped":
        return sample(rng, world, change_sign=-1.0)
    raise ValueError(defect)


DEFECTS = ["shuffled_space", "wrong_composition", "mean_collapse", "de_flipped"]
# columns we expect to move clearly (z above Z_MOVE clean-noise SDs)
Z_MOVE = 8.0
EXPECTED_PATTERN = {"shuffled_space": ["spatial"],
                    "wrong_composition": ["composition", "de_direction", "expression"],
                    "mean_collapse": ["expression"],
                    "de_flipped": ["de_direction", "expression"]}


def pattern(row, z_move=Z_MOVE):
    return sorted(k for k, v in row.items() if v > z_move)


def fingerprint(seed, n_clean=12):
    world = make_world(seed)
    rng = np.random.default_rng(seed + 1)
    truth = sample(rng, world)
    ref = sample(rng, world, change_sign=0.0)
    centroids = world["base"] + world["change"]  # toy: known type centroids (log scale)
    clean = [toy_metrics(defect_prediction(rng, world, "clean"), truth, ref, centroids)
             for _ in range(n_clean)]
    keys = list(clean[0])
    mu = {k: np.mean([c[k] for c in clean]) for k in keys}
    sd = {k: np.std([c[k] for c in clean], ddof=1) + 1e-6 for k in keys}
    table = {}
    for d in DEFECTS:
        m = toy_metrics(defect_prediction(rng, world, d), truth, ref, centroids)
        table[d] = {k: (m[k] - mu[k]) / sd[k] for k in keys}
    return mu, sd, table


def run(seed):
    mu, sd, table = fingerprint(seed)
    out = {}
    for d, row in table.items():
        out[d] = {"z_by_metric": {k: _r(v, 1) for k, v in row.items()},
                  "columns_that_move": pattern(row),
                  "expected_columns": EXPECTED_PATTERN[d]}
    return {"seed": seed,
            "clean_mean_distance": {k: _r(v, 4) for k, v in mu.items()},
            "clean_seed_sd": {k: _r(v, 4) for k, v in sd.items()},
            "defect_fingerprints": out,
            "patterns_match_expected": all(
                v["columns_that_move"] == v["expected_columns"] for v in out.values()),
            "patterns_all_distinct": len({tuple(v["columns_that_move"]) for v in out.values()}) == len(out)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
