#!/usr/bin/env python3
"""Methods Kit 190: applicability domain, flagging inputs outside the training data.

A model is only trustworthy where it has seen data. Before reporting a
prediction for a new cell (or tissue, or stage), ask whether that cell looks
like the training set. Two standard checks from the QSAR literature are
implemented: leverage (the hat value x' (X'X)^-1 x, flagged above 3(p+1)/n)
and the mean distance to the k nearest training points, flagged above the
95th percentile of the same quantity measured on the training cells
themselves. A per-feature range check is included to show what it misses.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


class ApplicabilityDomain:
    def __init__(self, k=5, quantile=0.95):
        self.k, self.quantile = k, quantile

    def fit(self, X):
        X = np.asarray(X, float)
        self.mu, self.sd = X.mean(0), X.std(0) + 1e-12
        Z = (X - self.mu) / self.sd
        self.Z = Z
        n, p = Z.shape
        A = np.c_[np.ones(n), Z]
        self.G = np.linalg.pinv(A.T @ A)
        self.lev_threshold = 3.0 * (p + 1) / n
        d = self._knn_dist(Z, exclude_self=True)
        self.knn_threshold = float(np.quantile(d, self.quantile))
        self.lo, self.hi = X.min(0), X.max(0)
        return self

    def _knn_dist(self, Z, exclude_self=False):
        d2 = (Z ** 2).sum(1)[:, None] - 2 * Z @ self.Z.T + (self.Z ** 2).sum(1)[None, :]
        d2 = np.sqrt(np.maximum(d2, 0))
        if exclude_self:
            np.fill_diagonal(d2, np.inf)
        return np.sort(d2, axis=1)[:, :self.k].mean(1)

    def leverage(self, X):
        Z = (np.asarray(X, float) - self.mu) / self.sd
        A = np.c_[np.ones(len(Z)), Z]
        return np.einsum("ij,jk,ik->i", A, self.G, A)

    def knn_distance(self, X):
        return self._knn_dist((np.asarray(X, float) - self.mu) / self.sd)

    def flags(self, X):
        """Boolean arrays (True = outside the domain) for each rule."""
        X = np.asarray(X, float)
        return {"leverage": self.leverage(X) > self.lev_threshold,
                "knn": self.knn_distance(X) > self.knn_threshold,
                "range": np.any((X < self.lo) | (X > self.hi), axis=1)}


def make_correlated(rng, n, d=6, rho=0.95):
    C = np.full((d, d), rho) + (1 - rho) * np.eye(d)
    return rng.multivariate_normal(np.zeros(d), C, n)


def true_fn(X):
    return np.sin(X[:, 0]) + 0.5 * X[:, 1] * X[:, 2]


def quad_features(X):
    """Intercept, linear terms and squares of the first three features (the model being checked)."""
    return np.c_[np.ones(len(X)), X, X[:, :3] ** 2]


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    d, n = 6, 800
    Xtr = make_correlated(rng, n, d)
    ytr = true_fn(Xtr) + rng.normal(0, 0.1, n)
    w = np.linalg.lstsq(quad_features(Xtr), ytr, rcond=None)[0]
    ad = ApplicabilityDomain().fit(Xtr)
    Xin = make_correlated(rng, 2000, d)
    # off-manifold cells: flip the sign of every second gene, so each gene stays inside its
    # training range but the genes move against the correlation they had in training
    Xoff = Xin.copy()
    Xoff[:, 1::2] *= -1
    Xfar = make_correlated(rng, 2000, d) * 3.0                # a different, wider population
    out = {"item": "190-applicability-domain", "seed": seed, "n_train": n, "n_features": d,
           "thresholds": {"leverage": _r(ad.lev_threshold), "knn_distance": _r(ad.knn_threshold)}}
    sets = {"fresh_in_distribution": Xin, "off_manifold_inside_every_range": Xoff, "wider_population": Xfar}
    for name, X in sets.items():
        f = ad.flags(X)
        err = np.abs(quad_features(X) @ w - true_fn(X))
        out[name] = {"flagged_by_" + k: _r(v.mean(), 3) for k, v in f.items()}
        out[name]["median_abs_error_of_model"] = _r(np.median(err), 3)
    f = ad.flags(Xfar)["knn"]
    errfar = np.abs(quad_features(Xfar) @ w - true_fn(Xfar))
    out["wider_population"]["median_error_flagged_by_knn"] = _r(np.median(errfar[f]), 3) if f.any() else None
    out["wider_population"]["median_error_not_flagged_by_knn"] = _r(np.median(errfar[~f]), 3) if (~f).any() else None
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
