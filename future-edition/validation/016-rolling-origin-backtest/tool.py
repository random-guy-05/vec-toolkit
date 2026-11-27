"""Toolkit 016: a rolling-origin backtest for extrapolation to a later stage, showing that
which origins you backtest on decides which method you pick.

Extrapolating one or two stages past the last observation is tested by pretending an earlier
stage o is the last one and forecasting o + h. If expression programmes accelerate early and
saturate late, early origins reward trend-following, while late origins (the regime the real
target lives in) reward copying or damping. The tool reports errors per method and horizon
for early, late and all origins, next to the error on the unseen target.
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


def forecast(history, h, method, phi=0.5):
    """history: (stages, genes) up to the origin. Returns the stage origin + h forecast."""
    last = history[-1]
    if method == "copy":
        return last.copy()
    slope = history[-1] - history[-2]
    if method == "linear":
        return last + h * slope
    if method == "damped":
        return last + slope * sum(phi ** k for k in range(1, h + 1))
    raise ValueError(method)


def rolling_origin(data, origins, h, methods=("copy", "linear", "damped")):
    """Mean RMSE per method over origins o (forecasting stage o + h from stages <= o)."""
    out = {m: [] for m in methods}
    for o in origins:
        if o + h >= len(data) or o < 1:
            continue
        hist = data[: o + 1]
        for m in methods:
            out[m].append(np.sqrt(np.mean((forecast(hist, h, m) - data[o + h]) ** 2)))
    return {m: float(np.mean(v)) if v else -1.0 for m, v in out.items()}


class Programme:
    """Logistic expression programmes switching on between stages 3.5 and 7.5."""

    def __init__(self, rng, genes=100, n_obs=10, noise=0.03):
        self.K = rng.uniform(1, 4, genes)
        self.c = rng.uniform(3.5, 7.5, genes)
        self.w = rng.uniform(0.7, 1.4, genes)
        self.base = rng.normal(0, 0.5, genes)
        self.n_obs = n_obs
        t = np.arange(n_obs)
        self.obs = np.array([self.truth(s) for s in t]) + rng.normal(0, noise, (n_obs, genes)) * self.K

    def truth(self, t):
        return self.base + self.K / (1 + np.exp(-(t - self.c) / self.w))


def simulate(seed, reps=40, horizons=(1, 2)):
    rng = np.random.default_rng(seed)
    methods = ("copy", "linear", "damped")
    acc = {}
    for _ in range(reps):
        p = Programme(rng)
        for h in horizons:
            windows = {"early_origins": range(2, 5), "late_origins": range(9 - h - 2, 9 - h + 1),
                       "all_origins": range(1, 9 - h + 1)}
            for wname, origins in windows.items():
                r = rolling_origin(p.obs, origins, h)
                for m in methods:
                    acc.setdefault((h, wname, m), []).append(r[m])
            tgt = p.truth(p.n_obs - 1 + h)
            for m in methods:
                acc.setdefault((h, "unseen_target", m), []).append(
                    float(np.sqrt(np.mean((forecast(p.obs, h, m) - tgt) ** 2))))
    out = []
    for h in horizons:
        for wname in ("early_origins", "late_origins", "all_origins", "unseen_target"):
            row = {m: float(np.mean(acc[(h, wname, m)])) for m in methods}
            out.append({"horizon": h, "evaluated_on": wname, **{f"rmse_{m}": v for m, v in row.items()},
                        "best": min(row, key=row.get)})
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    print(json.dumps(_clean({"seed": args.seed, "observed_stages": "0..9", "damped_phi": 0.5,
                             "rows": simulate(args.seed)}), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
