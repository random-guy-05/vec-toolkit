"""Toolkit 019: calibrate a proxy that is itself noisy (it changes with the subsample or seed):
measure its replicate variance, shrink predictions for candidates measured with fewer
replicates than the anchors, and see why de-attenuating in the other direction backfires.

Model: proxy replicate x_r = x_true + e_r, e ~ N(0, s_e^2) (subsample/seed noise), and
x_true = a + b * real + u (file-specific mismatch). Regressing real on the anchors' R-replicate
mean x_bar gives the slope cov(y, x_true) / (var(x_true) + s_e^2 / R). For a candidate measured
with m replicates the best linear predictor with known moments uses
    beta_m = cov(y, x_bar) / (var(x_bar) - s_e^2 / R + s_e^2 / m),
with s_e^2 from the pooled within-file replicate variance. With m = R this is plain OLS. For
m < R (a quick single-seed proxy) it shrinks more and helps. For m > R it inflates the slope,
which with ~12 anchors amplifies slope-estimation error and loses; the "capped" rule uses
min(m, R). The robust fix is to compute anchor proxies with as many replicates as candidates.
"""
import argparse
import json

import numpy as np


def _clean(o, nd=4):
    if isinstance(o, dict):
        return {k: _clean(v, nd) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v, nd) for v in o]
    if isinstance(o, np.ndarray):
        return _clean(o.tolist(), nd)
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return round(float(o), nd)
    return o


def pooled_within_variance(reps):
    """reps: (n_files, R) replicate proxy values. Unbiased pooled within-file variance."""
    reps = np.asarray(reps, float)
    return float(np.mean(reps.var(1, ddof=1)))


def calibrate(reps, y):
    """Returns the pieces needed to predict for any replicate count."""
    reps = np.asarray(reps, float)
    y = np.asarray(y, float)
    xbar = reps.mean(1)
    se2 = pooled_within_variance(reps)
    cov = float(np.cov(xbar, y, ddof=1)[0, 1])
    var_xbar = float(xbar.var(ddof=1))
    return {"R": reps.shape[1], "x_mean": float(xbar.mean()), "y_mean": float(y.mean()), "cov": cov,
            "var_xbar": var_xbar, "s_e2": se2, "reliability_anchor": max(var_xbar - se2 / reps.shape[1], 1e-12) / var_xbar}


def predict(cal, x_cand_mean, m, rule="capped"):
    """Predict real score from a candidate proxy averaged over m replicates.
    rule: "plain" (OLS, ignores m), "full" (beta_m), "capped" (beta_min(m, R))."""
    if rule == "plain":
        denom = cal["var_xbar"]
    else:
        m_eff = min(m, cal["R"]) if rule == "capped" else m
        denom = max(cal["var_xbar"] - cal["s_e2"] / cal["R"], 1e-12) + cal["s_e2"] / m_eff
    return cal["y_mean"] + cal["cov"] / denom * (x_cand_mean - cal["x_mean"])


def make_files(rng, n, R, a=20.0, b=0.6, sd_u=0.8, sd_e=2.5):
    y = rng.uniform(60, 80, n)
    x_true = a + b * y + rng.normal(0, sd_u, n)
    reps = x_true[:, None] + rng.normal(0, sd_e, (n, R))
    return reps, y


def simulate(seed, n=12, R=3, ms=(1, 3, 30), reps=1500):
    rng = np.random.default_rng(seed)
    out = []
    se2_est, rel = [], []
    for m in ms:
        errs = {"plain": [], "full": [], "capped": []}
        for _ in range(reps):
            anc, y = make_files(rng, n, R)
            cal = calibrate(anc, y)
            if m == ms[0]:
                se2_est.append(cal["s_e2"])
                rel.append(cal["reliability_anchor"])
            cand, yc = make_files(rng, 1, m)
            xm = cand.mean()
            for rule in errs:
                errs[rule].append(predict(cal, xm, m, rule) - yc[0])
        out.append({"candidate_replicates_m": m,
                    **{f"rmse_{r}": float(np.sqrt(np.mean(np.square(v)))) for r, v in errs.items()}})
    return {"anchors": n, "anchor_replicates_R": R, "true_s_e2": 6.25, "mean_estimated_s_e2": float(np.mean(se2_est)),
            "mean_anchor_reliability": float(np.mean(rel)), "by_candidate_replicates": out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    print(json.dumps(_clean({"seed": args.seed, **simulate(args.seed)}), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
