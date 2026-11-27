"""Toolkit 018: measure how much a local proxy flatters each method on analog problems whose
truth is known, and correct the proxy scores on the real problem by that per-method bias.

A cheap proxy truth for an unobserved stage is usually built with a modelling assumption
(here: the average of the two neighbouring stages from a second specimen). A method that makes
the same assumption agrees with the proxy almost perfectly and is over-rated. On analog
problems (observed stages hidden the same way, with the same gap) both the proxy error and the
true error are computable, so
    bias_m = mean over analogs (proxy_error_m - true_error_m),
    corrected_m(target) = proxy_error_m(target) - bias_m.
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


METHODS = ("linear", "cubic", "copy_previous")


class Atlas:
    """Sigmoid gene programmes; specimens A and B observed every 0.25 stage, target missing.
    Specimen C (the organisers' truth) is used only to score the target."""

    def __init__(self, rng, genes=80, step=0.25, t_max=4.0, target=2.25, noise=0.06):
        self.base = rng.normal(0, 1, genes)
        self.amp = rng.normal(0, 2, genes)
        self.centre = rng.uniform(0.75, 3.75, genes)
        self.width = rng.uniform(0.15, 0.6, genes)
        self.h, self.target = step, target
        stages = [round(s, 6) for s in np.arange(0, t_max + 1e-9, step) if abs(s - target) > 1e-9]
        self.A = {s: self.truth(s) + rng.normal(0, noise, genes) for s in stages}
        self.B = {s: self.truth(s) + rng.normal(0, noise, genes) for s in stages}
        self.C_target = self.truth(target) + rng.normal(0, noise, genes)

    def truth(self, t):
        return self.base + self.amp / (1 + np.exp(-(t - self.centre) / self.width))


def _g(d, t):
    return d.get(round(t, 6))


def method_prediction(atlas, t, method):
    A, h = atlas.A, atlas.h
    if method == "linear":
        v = [_g(A, t - h), _g(A, t + h)]
        return None if any(x is None for x in v) else 0.5 * (v[0] + v[1])
    if method == "cubic":
        v = [_g(A, t + k * h) for k in (-3, -1, 1, 3)]
        return None if any(x is None for x in v) else (-v[0] + 9 * v[1] + 9 * v[2] - v[3]) / 16
    if method == "copy_previous":
        return _g(A, t - h)
    raise ValueError(method)


def proxy_truth(atlas, t):
    a, b = _g(atlas.B, t - atlas.h), _g(atlas.B, t + atlas.h)
    return None if a is None or b is None else 0.5 * (a + b)


def rmse(a, b):
    return float(np.sqrt(np.mean((a - b) ** 2)))


def analog_bias(atlas):
    """Per-method mean (proxy error - true error) over observed stages hidden like the target."""
    diffs = {m: [] for m in METHODS}
    for s in atlas.B:
        preds = {m: method_prediction(atlas, s, m) for m in METHODS}
        pt = proxy_truth(atlas, s)
        if pt is None or any(p is None for p in preds.values()):
            continue
        for m in METHODS:
            diffs[m].append(rmse(preds[m], pt) - rmse(preds[m], atlas.B[s]))
    return {m: float(np.mean(v)) for m, v in diffs.items()}, len(diffs[METHODS[0]])


def evaluate(atlas):
    t = atlas.target
    pt = proxy_truth(atlas, t)
    bias, n = analog_bias(atlas)
    rows = {}
    for m in METHODS:
        p = method_prediction(atlas, t, m)
        raw = rmse(p, pt)
        rows[m] = {"proxy_error": raw, "analog_bias": bias[m], "corrected_error": raw - bias[m],
                   "real_error": rmse(p, atlas.C_target)}
    return rows, n


def simulate(seed, reps=40):
    rng = np.random.default_rng(seed)
    pick_raw = pick_cor = 0
    mae_raw, mae_cor = [], []
    for _ in range(reps):
        rows, _ = evaluate(Atlas(rng))
        real_best = min(rows, key=lambda m: rows[m]["real_error"])
        pick_raw += min(rows, key=lambda m: rows[m]["proxy_error"]) == real_best
        pick_cor += min(rows, key=lambda m: rows[m]["corrected_error"]) == real_best
        mae_raw.append(np.mean([abs(r["proxy_error"] - r["real_error"]) for r in rows.values()]))
        mae_cor.append(np.mean([abs(r["corrected_error"] - r["real_error"]) for r in rows.values()]))
    return {"reps": reps, "raw_proxy_picks_real_best": pick_raw / reps, "corrected_picks_real_best": pick_cor / reps,
            "mae_raw_vs_real_error": float(np.mean(mae_raw)), "mae_corrected_vs_real_error": float(np.mean(mae_cor))}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    rows, n = evaluate(Atlas(np.random.default_rng(args.seed)))
    out = {"seed": args.seed, "example": {"n_analog_stages": n, "methods": rows}, "over_worlds": simulate(args.seed)}
    print(json.dumps(_clean(out), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
