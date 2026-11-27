"""Toolkit 125: within-stage pseudotime and the 'leading-edge cells' extrapolation.

Cells collected at one stage differ in maturity. A per-type pseudotime (generalised least
squares projection onto the stage-to-stage drift direction) orders them. A tempting
extrapolation copies the most advanced cells. For Gaussian types this is exactly a mean
shift along the drift direction, whether or not the pseudotime reflects real maturity,
with two costs: the spread along the drift collapses, and the reach is capped by how
many cells you are willing to select.
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


# ---------- normal helpers (stdlib only) ----------
def phi(z):
    return math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi)


def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def upper_quantile(q):
    """z with P(Z > z) = q, by bisection."""
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if 1 - Phi(mid) > q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def inverse_mills(q):
    """lambda(q) = E[Z | Z > z_q] = phi(z_q) / q."""
    return phi(upper_quantile(q)) / q


def truncated_var_ratio(q):
    """Var(Z | Z > z_q) / Var(Z) = 1 + z lambda - lambda^2."""
    z = upper_quantile(q); lam = phi(z) / q
    return 1 + z * lam - lam * lam


# ---------- simulator with per-cell maturity ----------
def sample_jittered(w, t, n, rng, s_c, labels=None):
    """Cells whose maturity is t + N(0, s_c^2); composition held at stage t."""
    if labels is None:
        labels = rng.choice(w.K, size=n, p=ds.composition(w, t))
    tau = t + s_c * rng.normal(size=len(labels))
    mu = w.a[labels] + w.b[labels] * tau[:, None] + w.c[labels] * (tau ** 2)[:, None]
    z = rng.normal(size=(len(labels), w.F))
    X = mu + np.einsum('ngf,nf->ng', w.load[labels], z) + w.within_sd * rng.normal(size=mu.shape)
    return labels, tau, X


# ---------- pseudotime ----------
def fit_pseudotime(lab_prev, X_prev, lab_last, X_last, K, t_last, dt=1.0, ridge=1e-3):
    """Per type: drift d_k = (m_last - m_prev)/dt, GLS direction Sigma^-1 d_k (Sigma from the last stage)."""
    models = {}
    for k in range(K):
        A, B = X_prev[lab_prev == k], X_last[lab_last == k]
        if len(A) < 3 or len(B) < X_last.shape[1] + 2:
            continue
        m = B.mean(0)
        d = (m - A.mean(0)) / dt
        S = np.cov(B.T) + ridge * np.eye(B.shape[1])
        u = np.linalg.solve(S, d)
        models[k] = {"m": m, "d": d, "u": u / float(u @ d), "t": t_last}
    return models


def pseudotime(models, labels, X):
    pt = np.full(len(labels), np.nan)
    for k, md in models.items():
        sel = labels == k
        pt[sel] = md["t"] + (X[sel] - md["m"]) @ md["u"]
    return pt


def closed_form(w, k, s_c):
    """True-parameter pseudotime noise and correlation for type k (linear drift)."""
    b = w.b[k]
    beta = float(b @ np.linalg.solve(ds.type_cov(w, k), b))
    sd_pt = math.sqrt(s_c ** 2 + 1 / beta)
    return {"sd_pt": sd_pt, "rho": s_c / sd_pt, "noise_sd": math.sqrt(1 / beta)}


def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    if np.std(rx) == 0 or np.std(ry) == 0:
        return 0.0
    return float(np.corrcoef(rx, ry)[0, 1])


# ---------- predictors ----------
def leading_edge(models, labels, X, h, rng, min_cells=10):
    """Per type, keep the largest top-pseudotime set whose mean pseudotime gain is >= h
    (at least `min_cells` cells), and resample it back to the type's cell count."""
    pt = pseudotime(models, labels, X)
    out = X.copy(); reach = {}
    for k, md in models.items():
        idx = np.flatnonzero(labels == k)
        order = idx[np.argsort(-pt[idx])]
        gains = np.cumsum(pt[order] - md["t"]) / np.arange(1, len(order) + 1)
        ok = np.flatnonzero(gains >= h)
        m = max(int(ok.max()) + 1 if len(ok) else 0, min_cells)
        keep = order[:m]
        out[idx] = X[keep[rng.integers(0, m, len(idx))]]
        reach[k] = {"selected": m, "gain": float(gains[m - 1]), "max_gain_at_min_cells": float(gains[min_cells - 1])}
    return out, reach


def mean_shift(models, labels, X, h):
    out = X.copy()
    for k, md in models.items():
        out[labels == k] += h * md["d"]
    return out


# ---------- evaluation (illustrative) ----------
def energy_full(A, B):
    def md(P, Q):
        return np.sqrt(ds.sqdist(P, Q)).mean()
    return float(2 * md(A, B) - md(A, A) - md(B, B))


def type_mean_rmse(labels, X, truth_means, comp):
    tab = ds.type_mean_table(labels, X, truth_means.shape[0])
    per = np.nanmean((tab - truth_means) ** 2, 1)
    return float(np.sqrt((comp * per).sum()))


def drift_spread_ratio(w, labels, P, labT, T):
    """Mean over types of Var(v_k . x) for prediction / truth, with the evaluator's true
    GLS drift direction v_k = Sigma_k^-1 b_k (known only because the data are synthetic)."""
    r = []
    for k in range(w.K):
        v = np.linalg.solve(ds.type_cov(w, k), w.b[k])
        r.append(np.var(P[labels == k] @ v) / np.var(T[labT == k] @ v))
    return float(np.mean(r))


def scenario(seed, s_c, n=3000, t_last=4.0, horizons=(0.25, 0.5, 1.0), qs=(0.5, 0.2, 0.05)):
    w = ds.make_world(seed, comp_slope_sd=0.0)
    rng = np.random.default_rng([seed, int(s_c * 1000)])
    lp, _, Xp = sample_jittered(w, t_last - 1, n, rng, s_c)
    ll, tau, Xl = sample_jittered(w, t_last, n, rng, s_c)
    models = fit_pseudotime(lp, Xp, ll, Xl, w.K, t_last)
    pt = pseudotime(models, ll, Xl)
    comp = ds.composition(w, t_last)

    cf = {k: closed_form(w, k, s_c) for k in models}
    sel = []
    for q in qs:
        emp_gain, emp_mat, emp_var, cf_gain, cf_mat = [], [], [], [], []
        for k in models:
            i = np.flatnonzero(ll == k)
            top = i[pt[i] >= np.quantile(pt[i], 1 - q)]
            emp_gain.append(pt[top].mean() - t_last)
            emp_mat.append(tau[top].mean() - t_last)
            emp_var.append(np.var(pt[top]) / np.var(pt[i]))
            cf_gain.append(cf[k]["sd_pt"] * inverse_mills(q))
            cf_mat.append(s_c ** 2 / cf[k]["sd_pt"] * inverse_mills(q))
        sel.append({"top_fraction": q,
                    "pseudotime_gain": {"empirical": round(float(np.mean(emp_gain)), 4),
                                        "closed_form": round(float(np.mean(cf_gain)), 4)},
                    "true_maturity_gain": {"empirical": round(float(np.mean(emp_mat)), 4),
                                           "closed_form": round(float(np.mean(cf_mat)), 4)},
                    "pseudotime_var_ratio": {"empirical": round(float(np.mean(emp_var)), 4),
                                             "closed_form": round(truncated_var_ratio(q), 4)}})

    preds = []
    for h in horizons:
        t = t_last + h
        lT, _, XT = sample_jittered(w, t, n, rng, s_c, labels=ll)
        _, _, Xo = sample_jittered(w, t, n, rng, s_c, labels=ll)
        le, reach = leading_edge(models, ll, Xl, h, rng)
        methods = {"oracle_resample": Xo, "copy_last": Xl, "mean_shift": mean_shift(models, ll, Xl, h),
                   "leading_edge": le}
        sub = rng.choice(n, 800, replace=False)
        truth_means = ds.type_means(w, t)
        preds.append({
            "horizon": h,
            "leading_edge_cells_selected_per_type": int(np.mean([r["selected"] for r in reach.values()])),
            "leading_edge_reached_horizon": bool(all(r["gain"] >= h - 1e-12 for r in reach.values())),
            "methods": {nm: {"type_mean_rmse": round(type_mean_rmse(ll, P, truth_means, comp), 4),
                             "drift_spread_ratio": round(drift_spread_ratio(w, ll, P, lT, XT), 4),
                             "energy": round(energy_full(P[sub], XT[sub]), 4)}
                        for nm, P in methods.items()}})
    return {"maturity_sd": s_c,
            "pseudotime_noise_sd_closed_form": round(float(np.mean([c["noise_sd"] for c in cf.values()])), 4),
            "spearman_pseudotime_vs_maturity": {"empirical": round(float(np.mean(
                [spearman(pt[ll == k], tau[ll == k]) for k in models])), 4),
                "pearson_closed_form": round(float(np.mean([c["rho"] for c in cf.values()])), 4)},
            "selection": sel, "extrapolation": preds}


def run(seed=7):
    return {"item": "125-pseudotime-leading-edge", "seed": seed,
            "setup": "stages 3 and 4, 3000 cells each, 30 genes, 4 types, composition frozen; predict 4 + h",
            "scenarios": [scenario(seed, 0.4), scenario(seed, 0.0)]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
