"""Toolkit 009: detect calibration drift as new anchors arrive, with standardized one-step
prediction residuals and a CUSUM alarm, then compare a pooled refit with a family-aware refit.

Before a new real score is folded into the calibration, predict it from the existing fit.
Under a stable proxy-to-real relation the standardized residual
    z = (y_new - yhat) / sqrt(s^2 (1 + h_new))
is roughly N(0, 1). A run of same-signed z (for example a new method family that the proxy
over-rates) trips a two-sided CUSUM (k = 0.5, h = 5, z clipped at 3) long before the pooled LOO error looks bad.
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


def _X(x, fam=None):
    cols = [np.ones(len(x)), np.asarray(x, float)]
    if fam is not None:
        cols.append(np.asarray(fam, float))
    return np.column_stack(cols)


def standardized_residuals(x, y, min_fit=5):
    """One-step-ahead z for anchors min_fit..n-1, each predicted from the anchors before it."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    z = []
    for t in range(min_fit, len(x)):
        X = _X(x[:t])
        XtX_inv = np.linalg.inv(X.T @ X)
        c = XtX_inv @ X.T @ y[:t]
        s2 = np.sum((y[:t] - X @ c) ** 2) / (t - 2)
        xn = np.array([1.0, x[t]])
        h = xn @ XtX_inv @ xn
        z.append(float((y[t] - xn @ c) / np.sqrt(s2 * (1 + h))))
    return np.array(z)


def cusum(z, k=0.5, h=5.0, clip=3.0):
    """Two-sided CUSUM on z clipped to [-clip, clip] (z has t-like tails with few anchors, so
    one wild residual should not raise the alarm on its own). Returns the index into z of the
    first alarm, or -1."""
    sp = sn = 0.0
    for i, zi in enumerate(np.clip(np.asarray(z, float), -clip, clip)):
        sp = max(0.0, sp + zi - k)
        sn = max(0.0, sn - zi - k)
        if sp > h or sn > h:
            return i
    return -1


def loo_mae(X, y):
    H = X @ np.linalg.pinv(X.T @ X) @ X.T
    e = (y - H @ y) / (1 - np.diag(H))
    return float(np.mean(np.abs(e)))


def make_stream(rng, n_a=9, n_b=7, offset=-4.0, noise=1.0):
    """Family A anchors first, then family B, whose real score sits offset points away from
    what the proxy implies (the proxy over-rates B when offset < 0)."""
    y = rng.uniform(55, 85, n_a + n_b)
    fam = np.r_[np.zeros(n_a), np.ones(n_b)]
    x = (y - 10.0 - offset * fam) / 1.25 + rng.normal(0, noise / 1.25, y.size)
    return x, y, fam


def simulate(seed, reps=200):
    rng = np.random.default_rng(seed)
    x, y, fam = make_stream(rng)
    z = standardized_residuals(x, y)
    alarm = cusum(z)
    ex = {"z": z.tolist(), "first_family_b_index_in_z": 9 - 5,
          "alarm_index_in_z": alarm,
          "loo_mae_pooled": loo_mae(_X(x), y), "loo_mae_family_term": loo_mae(_X(x, fam), y)}
    det, fa, delay = 0, 0, []
    for _ in range(reps):
        x, y, fam = make_stream(rng)
        a = cusum(standardized_residuals(x, y))
        det += a >= 4
        if a >= 4:
            delay.append(a - 4)
        fa += cusum(standardized_residuals(*make_stream(rng, offset=0.0)[:2])) >= 0
    return {"example": ex, "detection_rate": det / reps, "mean_delay_anchors": float(np.mean(delay)) if delay else -1.0,
            "false_alarm_rate_no_drift": fa / reps}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    print(json.dumps(_clean({"seed": args.seed, "offset_points": -4.0, "noise_sd": 1.0, **simulate(args.seed)}),
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
