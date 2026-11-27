"""Toolkit 015: a held-out-stage backtest for interpolation methods, and why its stage gap
must match the real task's gap.

To choose an interpolation method for an unobserved stage t* between observed stages t* - H
and t* + H, hide observed stages s and predict them from s +/- h. The two error sources scale
differently with the gap: truncation error grows with h (linear ~ h^2 f'', cubic ~ h^4 f''''),
while measurement noise does not shrink with h, and the cubic stencil amplifies it (sum of
squared weights 164/256 = 0.64 vs 0.5 for the linear midpoint). A backtest at a gap smaller
than the task's is therefore noise-dominated and can prefer a different method than the
task's curvature-dominated regime. The tool reports backtest errors at several gaps next to
the error on the real target, which the backtest never sees.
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


def linear_mid(f_m1, f_p1):
    return 0.5 * (f_m1 + f_p1)


def cubic_mid(f_m3, f_m1, f_p1, f_p3):
    """Lagrange cubic through t-3h, t-h, t+h, t+3h evaluated at t."""
    return (-f_m3 + 9 * f_m1 + 9 * f_p1 - f_p3) / 16.0


class Series:
    """Sigmoid gene switches observed on a stage grid with measurement noise; the target stage
    is removed from the observations."""

    def __init__(self, rng, genes=80, step=0.125, t_max=4.0, target=2.0, noise=0.05):
        self.base = rng.normal(0, 1, genes)
        self.amp = rng.normal(0, 2, genes)
        self.centre = rng.uniform(0.5, 3.5, genes)
        self.width = rng.uniform(0.08, 0.6, genes)
        self.step, self.target = step, target
        self.stages = np.round(np.arange(0, t_max + 1e-9, step), 6)
        self.obs = {float(s): self.truth(s) + rng.normal(0, noise, genes) for s in self.stages
                    if abs(s - target) > 1e-9}

    def truth(self, t):
        return self.base + self.amp / (1 + np.exp(-(t - self.centre) / self.width))

    def get(self, t):
        return self.obs.get(float(np.round(t, 6)))


def predict(series, t, h, method):
    if method == "linear":
        a, b = series.get(t - h), series.get(t + h)
        return None if a is None or b is None else linear_mid(a, b)
    vals = [series.get(t + k * h) for k in (-3, -1, 1, 3)]
    return None if any(v is None for v in vals) else cubic_mid(*vals)


def backtest(series, h, methods=("linear", "cubic")):
    """Mean RMSE over hidden observed stages whose full stencils (for every method) are observed."""
    errs = {m: [] for m in methods}
    for s in series.obs:
        preds = {m: predict(series, s, h, m) for m in methods}
        if any(p is None for p in preds.values()):
            continue
        for m in methods:
            errs[m].append(np.sqrt(np.mean((preds[m] - series.obs[s]) ** 2)))
    n = len(errs[methods[0]])
    return {"n_targets": n, **{m: float(np.mean(v)) if n else -1.0 for m, v in errs.items()}}


def target_error(series, H, methods=("linear", "cubic")):
    t = series.target
    return {m: float(np.sqrt(np.mean((predict(series, t, H, m) - series.truth(t)) ** 2))) for m in methods}


def simulate(seed, H=0.5, reps=30):
    rng = np.random.default_rng(seed)
    gaps = (H / 4, H / 2, H)
    agree = {g: 0 for g in gaps}
    bt = {g: {"linear": [], "cubic": []} for g in gaps}
    tg = {"linear": [], "cubic": []}
    for _ in range(reps):
        s = Series(rng)
        te = target_error(s, H)
        best_t = min(te, key=te.get)
        for m in tg:
            tg[m].append(te[m])
        for g in gaps:
            b = backtest(s, g)
            for m in ("linear", "cubic"):
                bt[g][m].append(b[m])
            agree[g] += min(("linear", "cubic"), key=lambda m: b[m]) == best_t
    return {"task_gap_H": H,
            "backtest": [{"gap": g, "rmse_linear": float(np.mean(bt[g]["linear"])),
                          "rmse_cubic": float(np.mean(bt[g]["cubic"])),
                          "picks_same_method_as_target": agree[g] / reps} for g in gaps],
            "target_rmse": {m: float(np.mean(v)) for m, v in tg.items()},
            "target_cubic_wins_fraction": float(np.mean(np.array(tg["cubic"]) < np.array(tg["linear"])))}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    print(json.dumps(_clean({"seed": args.seed, **simulate(args.seed)}), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
