"""Hackability probes: transformations that degrade a prediction must not raise its score.

Takes a good synthetic prediction, applies degrading transformations (collapse toward
cluster centroids, duplicate the best-fitting cells, drop a cell type, add outliers) and
reports, per scorer, VIOLATION (score goes up beyond resampling noise) or INSENSITIVE
(no change beyond noise). The tolerance is data-driven: 2 x SD of the score over fresh
good predictions.
"""
import argparse
import json

import numpy as np


def _sqd(a, b):
    return np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T, 0.0)


def knn_precision(pred, truth):
    """Fraction of predicted cells within r of some truth cell (r = median truth NN distance)."""
    dt = np.sqrt(_sqd(truth, truth)); np.fill_diagonal(dt, np.inf)
    r = np.median(dt.min(1))
    return float((np.sqrt(_sqd(pred, truth)).min(1) <= r).mean())


def mean_correlation(pred, truth):
    return float(np.corrcoef(pred.mean(0), truth.mean(0))[0, 1])


def neg_energy(pred, truth):
    md = lambda a, b: float(np.sqrt(_sqd(a, b)).mean())
    return -(2 * md(pred, truth) - md(pred, pred) - md(truth, truth))


SCORERS = {"knn_precision_only": knn_precision, "mean_profile_correlation": mean_correlation,
           "negative_energy_distance": neg_energy}


def sample(rng, n, centers, props=(0.5, 0.3, 0.2)):
    lab = rng.choice(len(centers), n, p=list(props))
    return centers[lab] + rng.normal(size=(n, centers.shape[1])), lab


def transforms(pred, lab, truth, centers, rng):
    n = len(pred)
    nn = np.sqrt(_sqd(pred, truth)).min(1)
    best = np.argsort(nn)[: n // 10]
    keep = lab != np.argmin(np.bincount(lab, minlength=len(centers)))
    out = {
        "collapse_to_centroids_50pct": centers[lab] + 0.5 * (pred - centers[lab]),
        "duplicate_best_10pct": pred[np.resize(best, n)],
        "drop_rarest_type": pred[keep][rng.choice(keep.sum(), n)],
        "add_5pct_far_outliers": pred.copy(),
    }
    k = n // 20
    out["add_5pct_far_outliers"][:k] = pred[:k] + 12.0
    return out


def run_demo(seed, n=400, d=8, n_ref=8):
    rng = np.random.default_rng(seed)
    centers = rng.normal(0, 3.0, (3, d))
    truth, _ = sample(rng, n, centers)
    goods = [sample(rng, n, centers) for _ in range(n_ref)]
    pred, lab = goods[0]
    tr = transforms(pred, lab, truth, centers, rng)
    out = {}
    for name, sc in SCORERS.items():
        ref = np.array([sc(g, truth) for g, _ in goods])
        tol = 2.0 * float(ref.std(ddof=1))
        base = sc(pred, truth)
        rows = {}
        for tname, x in tr.items():
            delta = sc(x, truth) - base
            verdict = "VIOLATION" if delta > tol else ("INSENSITIVE" if abs(delta) <= tol else "penalised")
            rows[tname] = {"delta": round(float(delta), 5), "verdict": verdict}
        out[name] = {"good_score": round(float(base), 5), "tolerance": round(tol, 5), "probes": rows}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
