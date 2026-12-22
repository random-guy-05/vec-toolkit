"""Toolkit 135: predict for a distribution of stages, not a point stage.

A target population pooled over specimens is spread around its nominal stage.
A perfect point prediction at the nominal stage has the right means but is too
narrow; integrating the prediction over the stage distribution adds exactly the
missing b b^T s^2 spread along each type's direction of change.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def pooled_truth(w, t_star, s, n_specimens, n_per, rng):
    """Truth: n_specimens specimens at t ~ N(t*, s^2), n_per cells each."""
    t_spec = t_star + s * rng.normal(size=n_specimens)
    parts = [ds.sample_cells(w, float(t), n_per, rng) for t in t_spec]
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts]), t_spec


def point_prediction(sampler, t_star, n, rng):
    """sampler(t, n, rng) -> (labels, X). Every cell at the nominal stage."""
    return sampler(t_star, n, rng)


def integrated_prediction(sampler, t_star, s, n, rng, n_draws=64):
    """Mixture over stage draws t_j ~ N(t*, s^2) (stratified normal quantiles)."""
    q = (np.arange(n_draws) + 0.5) / n_draws
    z = np.sqrt(2) * _erfinv(2 * q - 1)
    sizes = np.full(n_draws, n // n_draws); sizes[: n - sizes.sum()] += 1
    parts = [sampler(float(t_star + s * zz), int(m), rng) for zz, m in zip(z, sizes) if m > 0]
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


def _erfinv(y):
    """Inverse error function (Giles' single-precision approximation, refined by Newton steps)."""
    y = np.asarray(y, float)
    wv = -np.log((1.0 - y) * (1.0 + y))
    small = wv < 5.0
    ws = wv - 2.5; wl = np.sqrt(np.maximum(wv, 5.0)) - 3.0
    ps = 2.81022636e-08
    for c in (3.43273939e-07, -3.5233877e-06, -4.39150654e-06, 0.00021858087, -0.00125372503,
              -0.00417768164, 0.246640727, 1.50140941):
        ps = c + ps * ws
    pl = -0.000200214257
    for c in (0.000100950558, 0.00134934322, -0.00367342844, 0.00573950773, -0.0076224613,
              0.00943887047, 1.00167406, 2.83297682):
        pl = c + pl * wl
    x = np.where(small, ps, pl) * y
    from math import erf, pi
    erf_v = np.vectorize(erf)
    for _ in range(2):
        x = x - (erf_v(x) - y) / (2 / np.sqrt(pi) * np.exp(-x * x))
    return x


def closed_form_type_cov(w, k, s):
    """Within-type covariance of the stage-integrated population under linear drift."""
    return ds.type_cov(w, k) + s ** 2 * np.outer(w.b[k], w.b[k])


def energy_full(A, B):
    def md(P, Q):
        return np.sqrt(ds.sqdist(P, Q)).mean()
    return float(2 * md(A, B) - md(A, A) - md(B, B))


def run(seed=7, t_star=3.0, spreads=(0.0, 0.5, 1.0), n=800, n_specimens=40, repeats=12):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed, comp_slope_sd=0.1)
    sampler = lambda t, m, r: ds.sample_cells(w, t, m, r)  # noqa: E731
    k = int(np.argmax(ds.composition(w, t_star)))
    out = {"item": "135-stage-jitter-integration", "seed": seed, "t_star": t_star,
           "n_specimens_in_truth": n_specimens, "repeats": repeats, "main_type": k, "results": {}}
    for s in spreads:
        e_pt, e_in, pb_pt, pb_in, v_tr, v_pt, v_in = [], [], [], [], [], [], []
        for _ in range(repeats):
            Lt, Xt, _ = pooled_truth(w, t_star, s, n_specimens, n // n_specimens, rng)
            Lp, Xp = point_prediction(sampler, t_star, n, rng)
            Li, Xi = integrated_prediction(sampler, t_star, s, n, rng)
            e_pt.append(energy_full(Xp, Xt)); e_in.append(energy_full(Xi, Xt))
            pb_pt.append(np.sqrt(((Xp.mean(0) - Xt.mean(0)) ** 2).mean()))
            pb_in.append(np.sqrt(((Xi.mean(0) - Xt.mean(0)) ** 2).mean()))
            v_tr.append(Xt[Lt == k].var(0).mean()); v_pt.append(Xp[Lp == k].var(0).mean())
            v_in.append(Xi[Li == k].var(0).mean())
        Lbig, Xbig = integrated_prediction(sampler, t_star, s, 30000, rng)
        cf = np.diag(closed_form_type_cov(w, k, s))
        emp = Xbig[Lbig == k].var(0)
        out["results"][f"s={s}"] = {
            "mean_energy_to_pooled_truth": {"point": round(float(np.mean(e_pt)), 4),
                                            "integrated": round(float(np.mean(e_in)), 4)},
            "integrated_wins_fraction": round(float(np.mean(np.array(e_in) < np.array(e_pt))), 3),
            "energy_gap_point_minus_integrated": {
                "mean": round(float(np.mean(np.array(e_pt) - np.array(e_in))), 4),
                "standard_error": round(float(np.std(np.array(e_pt) - np.array(e_in), ddof=1) / np.sqrt(repeats)), 4)},
            "mean_pseudobulk_rmse_to_pooled_truth": {"point": round(float(np.mean(pb_pt)), 4),
                                                     "integrated": round(float(np.mean(pb_in)), 4)},
            "main_type_mean_gene_variance": {
                "truth_pooled": round(float(np.mean(v_tr)), 4),
                "point": round(float(np.mean(v_pt)), 4),
                "integrated": round(float(np.mean(v_in)), 4),
                "closed_form_point": round(float(np.diag(ds.type_cov(w, k)).mean()), 4),
                "closed_form_integrated": round(float(cf.mean()), 4),
                "integrated_30k_cells": round(float(emp.mean()), 4),
            },
            "spread_sd_along_b": round(float(s * np.linalg.norm(w.b[k])), 4),
        }
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
