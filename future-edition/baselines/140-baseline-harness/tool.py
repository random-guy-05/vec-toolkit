"""Toolkit 140: a baseline comparison harness on a synthetic developmental simulator.

Runs a fixed set of simple temporal baselines across several scenarios (linear drift,
curved drift, strong composition shift, short and long horizon) and reports skill
relative to copy-last-stage, with replicate spread. Register your own baseline with
register_baseline(name, fn).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402

# A baseline is fn(train, t_target, rng, K) -> (labels, X)
#   train: dict {stage (float): (labels (n,) int, X (n, G) float)}
BASELINES = {}


def register_baseline(name, fn):
    """Add a baseline to the harness. fn(train, t_target, rng, K) -> (labels, X)."""
    BASELINES[name] = fn
    return fn


def _residuals(labels, X, K):
    res = {k: X[labels == k] - X[labels == k].mean(0) for k in range(K) if (labels == k).sum() >= 2}
    pooled = np.concatenate(list(res.values()))
    return res, pooled


def cells_from_model(means, comp, ref_labels, ref_X, n, rng):
    """Sample labels from comp, then add residuals of the same type from a reference stage."""
    K = len(comp)
    labels = rng.choice(K, size=n, p=comp)
    res, pooled = _residuals(ref_labels, ref_X, K)
    X = means[labels].copy()
    for k in range(K):
        m = np.flatnonzero(labels == k)
        if len(m):
            R = res.get(k, pooled)
            X[m] += R[rng.integers(0, len(R), len(m))]
    return labels, X


def trend_fit(train, t_target, K, shrink=1.0):
    """Per-type linear trend of type means and of log fractions, evaluated at t_target.

    shrink=1 is the full trend; shrink=0 returns the last stage's observed values.
    The prediction is last + shrink * (trend(t_target) - last)."""
    stages = sorted(train)
    t_last = stages[-1]
    G = train[t_last][1].shape[1]
    means = np.zeros((K, G))
    logf = np.zeros(K)
    for k in range(K):
        ts, ms, fs = [], [], []
        for s in stages:
            L, X = train[s]
            m = L == k
            fs.append(np.log((m.sum() + 0.5) / (len(L) + 0.5 * K)))
            if m.sum() >= 3:
                ts.append(s)
                ms.append(X[m].mean(0))
        if len(ts) >= 2:
            A = np.c_[np.ones(len(ts)), ts]
            coef = np.linalg.lstsq(A, np.array(ms), rcond=None)[0]
            last = ms[-1]
            means[k] = last + shrink * (coef[0] + coef[1] * t_target - last)
        elif ts:
            means[k] = ms[-1]
        else:
            means[k] = train[t_last][1].mean(0)
        A = np.c_[np.ones(len(stages)), stages]
        cf = np.linalg.lstsq(A, np.array(fs), rcond=None)[0]
        logf[k] = fs[-1] + shrink * (cf[0] + cf[1] * t_target - fs[-1])
    return means, ds.softmax(logf)


def copy_last(train, t_target, rng, K):
    return train[max(train)]


def train_mean(train, t_target, rng, K):
    return (np.concatenate([train[s][0] for s in sorted(train)]),
            np.concatenate([train[s][1] for s in sorted(train)]))


def linear_trend(train, t_target, rng, K):
    means, comp = trend_fit(train, t_target, K, 1.0)
    L, X = train[max(train)]
    return cells_from_model(means, comp, L, X, len(L), rng)


def shrunk_trend(train, t_target, rng, K):
    means, comp = trend_fit(train, t_target, K, 0.5)
    L, X = train[max(train)]
    return cells_from_model(means, comp, L, X, len(L), rng)


for _n, _f in (("copy_last", copy_last), ("train_mean", train_mean),
               ("linear_trend", linear_trend), ("shrunk_trend_0.5", shrunk_trend)):
    register_baseline(_n, _f)

SCENARIOS = {
    "linear_h1": dict(world={}, horizon=1),
    "linear_h3": dict(world={}, horizon=3),
    "curved_h3": dict(world={"curvature": 0.05}, horizon=3),
    "comp_shift_h3": dict(world={"comp_slope_sd": 1.0}, horizon=3),
    "static_h3": dict(world={"slope_sd": 0.0, "comp_slope_sd": 0.0}, horizon=3),
}
METRICS = ("type_mean_rmse", "comp_l1", "energy")


def score(pred, w, t, truth_X, rng):
    L, X = pred
    return {
        "type_mean_rmse": ds.type_mean_rmse(L, X, ds.type_means(w, t), ds.composition(w, t)),
        "comp_l1": ds.comp_l1(L, ds.composition(w, t)),
        "energy": ds.energy_distance(X, truth_X, rng, n=max(len(X), len(truth_X))),  # all cells: no subsampling noise
    }


def run_scenario(seed, spec, baselines, replicates=3, n=500, stages=(0, 1, 2, 3, 4)):
    raw = {name: {m: [] for m in METRICS} for name in list(baselines) + ["oracle_resample"]}
    for r in range(replicates):
        rseed = seed * 1000 + r
        rng = np.random.default_rng(rseed)
        w = ds.make_world(rseed, **spec["world"])
        train = {float(s): ds.sample_cells(w, float(s), n, rng) for s in stages}
        t = float(max(stages) + spec["horizon"])
        _, truth_X = ds.sample_cells(w, t, n, rng)
        preds = {name: fn(train, t, rng, w.K) for name, fn in baselines.items()}
        preds["oracle_resample"] = ds.sample_cells(w, t, n, rng)
        for name, p in preds.items():
            for m, v in score(p, w, t, truth_X, rng).items():
                raw[name][m].append(v)
    ref = raw["copy_last"]
    out = {}
    for name, d in raw.items():
        out[name] = {}
        for m in METRICS:
            err = np.array(d[m])
            ref_err = np.array(ref[m])
            per_rep = 1.0 - err / np.maximum(ref_err, 1e-12)
            out[name][m] = {"error_mean": round(float(err.mean()), 4),
                            "error_sd": round(float(err.std(ddof=1)) if len(err) > 1 else 0.0, 4),
                            "skill": round(float(1.0 - err.mean() / max(ref_err.mean(), 1e-12)), 3),
                            "wins_vs_copy_last": int((per_rep > 0).sum())}
    return out


def run(seed=7, baselines=None, scenarios=None, replicates=3):
    baselines = dict(BASELINES if baselines is None else baselines)
    assert "copy_last" in baselines, "skill is defined relative to copy_last"
    scenarios = SCENARIOS if scenarios is None else scenarios
    table = {name: run_scenario(seed, spec, baselines, replicates) for name, spec in scenarios.items()}
    winners = {sc: {m: max((b for b in res if b != "oracle_resample"),
                           key=lambda b: res[b][m]["skill"]) for m in METRICS}
               for sc, res in table.items()}
    return {"item": "140-baseline-harness", "seed": seed, "replicates": replicates,
            "skill_definition": "1 - mean error / mean error of copy_last over replicates; wins = replicates where the baseline beat copy_last",
            "best_non_oracle_baseline": winners, "table": table}


def summary(result):
    """Compact view: skill only, plus the replicate win count of each baseline vs copy_last."""
    return {
        "item": result["item"], "seed": result["seed"], "replicates": result["replicates"],
        "skill_definition": result["skill_definition"],
        "best_non_oracle_baseline": result["best_non_oracle_baseline"],
        "skill": {sc: {b: {m: r[m]["skill"] for m in METRICS} for b, r in res.items()}
                  for sc, res in result["table"].items()},
        "wins_vs_copy_last_type_mean_rmse": {sc: {b: r["type_mean_rmse"]["wins_vs_copy_last"] for b, r in res.items()}
                                             for sc, res in result["table"].items()},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--replicates", type=int, default=3)
    ap.add_argument("--full", action="store_true", help="print errors, error sd and wins for every metric")
    args = ap.parse_args()
    res = run(args.seed, replicates=args.replicates)
    print(json.dumps(res if args.full else summary(res), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
