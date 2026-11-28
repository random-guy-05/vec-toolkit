#!/usr/bin/env python3
"""Methods Kit 199: picking a validation set that looks like the target domain.

A random validation split answers "how well does the model do on cells like
the training cells?". When the model will be used on a shifted target (a
later stage, another donor or region) the better question is "how well does
it do on cells like the target?", and the answer can rank candidate models
differently. With unlabelled target cells you can choose the validation
cells to resemble the target:

  * group-level: hold out the source groups (donors, batches, stages) whose
    distribution is closest to the target by maximum mean discrepancy (MMD);
  * cell-level ("adversarial validation"): train a source-vs-target
    classifier and hold out the source cells it finds most target-like.

The chosen model is then refitted on all source cells. This item compares
the three splits by the target error of the model each one selects.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


# ---------------------------------------------------------------- distances and classifiers
def _sqdist(A, B):
    return np.maximum((A ** 2).sum(1)[:, None] - 2 * A @ B.T + (B ** 2).sum(1)[None, :], 0.0)


def median_bandwidth(X, rng, m=500):
    S = X[rng.choice(len(X), min(m, len(X)), replace=False)]
    d = np.sqrt(_sqdist(S, S)[np.triu_indices(len(S), 1)])
    return float(np.median(d))


def mmd2(X, Y, bw):
    """Unbiased squared MMD with a Gaussian kernel of bandwidth bw."""
    k = lambda A, B: np.exp(-_sqdist(A, B) / (2 * bw ** 2))
    Kxx, Kyy, Kxy = k(X, X), k(Y, Y), k(X, Y)
    n, m = len(X), len(Y)
    return float((Kxx.sum() - np.trace(Kxx)) / (n * (n - 1)) + (Kyy.sum() - np.trace(Kyy)) / (m * (m - 1)) - 2 * Kxy.mean())


def _sigmoid(z):
    return 0.5 * (1.0 + np.tanh(z / 2.0))


def domain_probability(Xs, Xt, l2=1e-2, iters=50):
    """P(target | x) for each source cell from a logistic source-vs-target
    classifier on linear + squared features (Newton steps, classes reweighted
    to equal total weight)."""
    F = np.vstack([Xs, Xt])
    F = np.c_[F, F ** 2]
    mu, sd = F.mean(0), F.std(0) + 1e-12
    A = np.c_[np.ones(len(F)), (F - mu) / sd]
    lab = np.r_[np.zeros(len(Xs)), np.ones(len(Xt))]
    sw = np.where(lab == 1, len(F) / (2 * len(Xt)), len(F) / (2 * len(Xs)))
    w = np.zeros(A.shape[1])
    pen = np.r_[0.0, np.full(A.shape[1] - 1, l2)]
    for _ in range(iters):
        p = _sigmoid(A @ w)
        g = A.T @ (sw * (p - lab)) + pen * w
        H = (A * (sw * p * (1 - p))[:, None]).T @ A + np.diag(pen)
        step = np.linalg.solve(H, g)
        w -= step
        if np.max(np.abs(step)) < 1e-9:
            break
    return _sigmoid(A[:len(Xs)] @ w)


def spearman(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1])


# ---------------------------------------------------------------- validation splits
def split_random(Xs, groups, Xt, frac, rng):
    return rng.permutation(len(Xs))[:int(round(frac * len(Xs)))]


def split_group_mmd(Xs, groups, Xt, frac, rng):
    """Hold out whole groups, closest to the target first, until at least
    frac of the cells are held out."""
    bw = median_bandwidth(np.vstack([Xs, Xt]), rng)
    Xt_sub = Xt[rng.permutation(len(Xt))[:400]]
    gs = np.unique(groups)
    d = [mmd2(Xs[groups == g][:400], Xt_sub, bw) for g in gs]
    held = []
    for g in gs[np.argsort(d)]:
        held.extend(np.nonzero(groups == g)[0])
        if len(held) >= frac * len(Xs):
            break
    return np.array(held)


def split_adversarial(Xs, groups, Xt, frac, rng):
    """Hold out the frac of source cells with the highest P(target | x)."""
    p = domain_probability(Xs, Xt)
    return np.argsort(-p)[:int(round(frac * len(Xs)))]


SPLITS = {"random": split_random, "group_mmd": split_group_mmd, "adversarial": split_adversarial}


# ---------------------------------------------------------------- candidate models and the task
def poly(X, degree):
    u = X[:, 0] / 3.0
    return np.c_[np.vander(u, degree + 1, increasing=True), X[:, 1:]]


def fit(X, y, degree, lam=1e-6):
    F = poly(X, degree)
    P = lam * np.eye(F.shape[1])
    P[0, 0] = 0
    return np.linalg.solve(F.T @ F + P, F.T @ y)


def mse(X, y, degree, w):
    return float(np.mean((poly(X, degree) @ w - y) ** 2))


def truth(X):
    return np.sin(1.4 * X[:, 0]) + 0.3 * X[:, 0] + 0.2 * X[:, 1]


def make_domains(rng, n_groups=8, n_per=150, target_mean=2.4, target_sd=0.45, noise=0.3, shift=True):
    """Source: groups (donors or stages) centred along gene programme x0 from
    -3 to 3; x1 is a second gene. Target: a narrow region near one end of the
    source range (or a draw like the source when shift=False)."""
    centres = np.linspace(-3, 3, n_groups)
    groups = np.repeat(np.arange(n_groups), n_per)
    Xs = np.c_[centres[groups] + rng.normal(0, 0.6, len(groups)), rng.normal(size=len(groups))]
    nt = 600
    if shift:
        Xt = np.c_[rng.normal(target_mean, target_sd, nt), rng.normal(size=nt)]
    else:
        g = rng.integers(0, n_groups, nt)
        Xt = np.c_[centres[g] + rng.normal(0, 0.6, nt), rng.normal(size=nt)]
    ys = truth(Xs) + noise * rng.normal(size=len(Xs))
    yt = truth(Xt) + noise * rng.normal(size=nt)
    return Xs, ys, groups, Xt, yt


DEGREES = tuple(range(1, 11))


def select_model(Xs, ys, groups, Xt, split, frac, rng, degrees=DEGREES):
    """Validation error per candidate degree for one split; returns
    (validation errors, held-out indices)."""
    val = SPLITS[split](Xs, groups, Xt, frac, rng)
    tr = np.setdiff1d(np.arange(len(Xs)), val)
    errs = np.array([mse(Xs[val], ys[val], d, fit(Xs[tr], ys[tr], d)) for d in degrees])
    return errs, val


def compare(seed, frac=0.2, shift=True, degrees=DEGREES):
    rng = np.random.default_rng(seed)
    Xs, ys, groups, Xt, yt = make_domains(rng, shift=shift)
    target_err = np.array([mse(Xt, yt, d, fit(Xs, ys, d)) for d in degrees])    # refit on all source cells
    out = {"target_error_by_degree": target_err}
    for name in SPLITS:
        errs, val = select_model(Xs, ys, groups, Xt, name, frac, np.random.default_rng([seed, 1]), degrees)
        k = int(np.argmin(errs))
        out[name] = {"chosen_degree": degrees[k], "regret": float(target_err[k] - target_err.min()),
                     "validation_estimate": float(errs[k]), "target_error": float(target_err[k]),
                     "rank_corr_with_target": spearman(errs, target_err),
                     "mean_x0_of_validation_cells": float(Xs[val, 0].mean())}
    return out


def run_demo(seed=7, reps=30):
    rs = [compare(seed * 100 + r) for r in range(reps)]
    null = [compare(seed * 100 + r, shift=False) for r in range(reps)]
    one = compare(seed * 100)
    out = {"item": "199-target-like-validation-set", "seed": seed,
           "setup": "8 source groups along x0 in [-3, 3], 150 cells each; target near x0 = 2.4; candidates = polynomial degree 1-10; 20% held out",
           "example_data_set": {"target_error_by_degree": [_r(v, 3) for v in one["target_error_by_degree"]],
                                **{n: {"chosen_degree": one[n]["chosen_degree"],
                                       "mean_x0_of_validation_cells": _r(one[n]["mean_x0_of_validation_cells"], 2)} for n in SPLITS}},
           "repeats": reps}
    for label, res in (("shifted_target", rs), ("target_like_source", null)):
        out[label] = {n: {"mean_regret": _r(np.mean([r[n]["regret"] for r in res])),
                          "fraction_picking_best_degree": _r(np.mean([r[n]["regret"] == 0 for r in res]), 3),
                          "mean_rank_corr_with_target_error": _r(np.mean([r[n]["rank_corr_with_target"] for r in res]), 3),
                          "mean_abs_gap_validation_vs_target_error": _r(np.mean([abs(r[n]["validation_estimate"] - r[n]["target_error"]) for r in res]))}
                      for n in SPLITS}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
