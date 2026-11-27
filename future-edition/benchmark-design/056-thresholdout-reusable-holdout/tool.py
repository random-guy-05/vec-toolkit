"""Thresholdout (Dwork et al. 2015): a reusable holdout for an organiser's validation endpoint.

Classic no-signal experiment: labels are random, features are noise. An analyst picks
features whose correlation with the label agrees on training and holdout, then reports
holdout accuracy of the resulting classifier. With raw holdout answers the reported
accuracy is well above 0.5 though fresh-data accuracy is 0.5. Thresholdout answers with
the training value unless training and holdout disagree by more than a noisy threshold,
and adds Laplace noise when it does reveal holdout information.
"""
import argparse
import json

import numpy as np


class Thresholdout:
    def __init__(self, train_vals_fn, hold_vals_fn, threshold, sigma, rng):
        self.tr, self.ho, self.T, self.sigma, self.rng = train_vals_fn, hold_vals_fn, threshold, sigma, rng
        self.T_hat = threshold + rng.laplace(0, 2 * sigma)
        self.overfit_detections = 0

    def query(self, phi):
        """phi maps a data matrix to per-row values; returns an estimate of E[phi] on holdout."""
        a, b = float(np.mean(phi(self.tr))), float(np.mean(phi(self.ho)))
        if abs(a - b) > self.T_hat + self.rng.laplace(0, 4 * self.sigma):
            self.overfit_detections += 1
            self.T_hat = self.T + self.rng.laplace(0, 2 * self.sigma)
            return b + self.rng.laplace(0, self.sigma)
        return a


def experiment(rng, n=1000, d=1000, k=100, mechanism="naive", T=None, sigma=0.005):
    if T is None:
        T = 4.0 / np.sqrt(n)               # 4 standard errors of a per-feature correlation
    Xtr, Xho, Xfr = (rng.normal(size=(n, d)) for _ in range(3))
    ytr, yho, yfr = (rng.choice([-1.0, 1.0], n) for _ in range(3))
    tr = np.column_stack([Xtr, ytr]); ho = np.column_stack([Xho, yho])
    if mechanism == "naive":
        ask = lambda phi: float(np.mean(phi(ho)))
    else:
        ask = Thresholdout(tr, ho, T, sigma, rng).query
    c_tr = (Xtr * ytr[:, None]).mean(0)
    c_ho = np.array([ask(lambda D, j=j: D[:, j] * D[:, -1]) for j in range(d)])
    agree = np.flatnonzero(np.sign(c_tr) == np.sign(c_ho))
    sel = agree[np.argsort(-np.abs(c_tr[agree]))][:k]
    w = np.sign(c_tr[sel])
    acc_fn = lambda D: (np.sign(D[:, sel] @ w) == D[:, -1]).astype(float)
    acc_tr = float(acc_fn(tr).mean())
    acc_ho = ask(acc_fn)
    acc_fr = float(acc_fn(np.column_stack([Xfr, yfr])).mean())
    return acc_tr, acc_ho, acc_fr


def run_demo(seed, reps=8):
    rng = np.random.default_rng(seed)
    out = {}
    for mech in ("naive", "thresholdout"):
        r = np.array([experiment(rng, mechanism=mech) for _ in range(reps)])
        out[mech] = {"train_acc": round(float(r[:, 0].mean()), 4),
                     "reported_holdout_acc": round(float(r[:, 1].mean()), 4),
                     "fresh_data_acc": round(float(r[:, 2].mean()), 4),
                     "holdout_minus_fresh": round(float((r[:, 1] - r[:, 2]).mean()), 4)}
    out["setup"] = {"n_per_split": 1000, "features": 1000, "selected": 100, "reps": reps,
                    "threshold": round(4.0 / np.sqrt(1000), 4), "sigma": 0.005,
                    "true_signal": "none (labels random)"}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
