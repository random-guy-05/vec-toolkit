"""Toolkit 124: extrapolating cell-type composition: raw proportions vs log-ratios vs multinomial ML.

Cell-type fractions drift over development. A straight line through the raw fractions
sums to one but goes negative a few stages out; a line through log-ratios stays on the
simplex but needs a pseudocount for types with zero cells, which biases rare types; a
multinomial-logit model fitted by maximum likelihood on the counts needs neither.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def counts_at(w, stages, n, rng):
    """(S, K) type counts from n cells per stage."""
    return np.stack([rng.multinomial(n, ds.composition(w, float(t))) for t in stages])


def _ols(stages, Y):
    D = np.stack([np.ones(len(stages)), np.asarray(stages, float)], 1)
    return np.linalg.lstsq(D, Y, rcond=None)[0]           # (2, K)


def raw_linear(stages, counts, t):
    """Per-type straight line through fractions. Sums to one exactly; can be negative."""
    F = counts / counts.sum(1, keepdims=True)
    c = _ols(stages, F)
    return c[0] + c[1] * t


def clip_renormalise(p):
    p = np.maximum(p, 0)
    return p / p.sum()


def logratio_linear(stages, counts, t, pseudo=0.5):
    """Line through log((n_k + pseudo) / (N + K pseudo)) per type, softmax at t."""
    K = counts.shape[1]
    L = np.log((counts + pseudo) / (counts.sum(1, keepdims=True) + K * pseudo))
    c = _ols(stages, L)
    return ds.softmax(c[0] + c[1] * t)


def multinomial_logit_fit(stages, counts, ridge=1e-6, n_iter=100, ref=0):
    """Maximum likelihood for p_k(t) = softmax(a + b t), Newton with step halving.

    `ref` is the type whose (a, b) are fixed at 0; predictions do not depend on it.
    A tiny ridge keeps parameters finite when a type has zero cells at every stage."""
    t = np.asarray(stages, float)
    S, K = counts.shape
    free = [k for k in range(K) if k != ref]
    N = counts.sum(1)
    D = np.stack([np.ones(S), t], 1)                       # (S, 2)
    theta = np.zeros((2, K))

    def loglik(th):
        lg = D @ th
        lg = lg - lg.max(1, keepdims=True)
        lp = lg - np.log(np.exp(lg).sum(1, keepdims=True))
        return float((counts * lp).sum() - ridge * (th ** 2).sum())

    cur = loglik(theta)
    for _ in range(n_iter):
        P = np.stack([ds.softmax(r) for r in D @ theta])  # (S, K)
        R = counts - N[:, None] * P
        grad = np.concatenate([D.T @ R[:, k] for k in free]) - 2 * ridge * theta[:, free].T.ravel()
        m = len(free)
        H = np.zeros((2 * m, 2 * m))
        for s in range(S):
            Wp = N[s] * (np.diag(P[s, free]) - np.outer(P[s, free], P[s, free]))
            H += np.kron(Wp, np.outer(D[s], D[s]))
        H += 2 * ridge * np.eye(2 * m)
        step = np.linalg.solve(H, grad).reshape(m, 2).T
        lam = 1.0
        while lam > 1e-6:
            th = theta.copy(); th[:, free] += lam * step
            new = loglik(th)
            if new >= cur - 1e-12:
                break
            lam /= 2
        theta, gain, cur = th, new - cur, new
        if abs(gain) < 1e-10:
            break
    return theta


def multinomial_logit(stages, counts, t, **kw):
    th = multinomial_logit_fit(stages, counts, **kw)
    return ds.softmax(th[0] + th[1] * t)


def copy_last(stages, counts, t):
    return counts[-1] / counts[-1].sum()


METHODS = {"copy_last": copy_last,
           "raw_linear_clipped": lambda s, c, t: clip_renormalise(raw_linear(s, c, t)),
           "logratio_linear_pseudo0.5": logratio_linear,
           "multinomial_logit_ml": multinomial_logit}


def l1(p, q):
    return float(np.abs(p - q).sum())


def scenario(w, stages, n, targets, reps, rng):
    out = {"cells_per_stage": n, "by_target": []}
    C = [counts_at(w, stages, n, rng) for _ in range(reps)]
    zero_share = float(np.mean([(c == 0).any(0).mean() for c in C]))
    for t in targets:
        truth = ds.composition(w, t)
        errs = {m: [l1(f(stages, c, t), truth) for c in C] for m, f in METHODS.items()}
        raw = [raw_linear(stages, c, t) for c in C]
        rare = int(np.argmin(truth))
        rare_pred = {m: float(np.mean([f(stages, c, t)[rare] for c in C])) for m, f in METHODS.items()}
        out["by_target"].append({
            "t_target": t, "horizon": t - stages[-1],
            "mean_l1": {m: round(float(np.mean(v)), 4) for m, v in errs.items()},
            "raw_linear_share_reps_with_negative": round(float(np.mean([(r < 0).any() for r in raw])), 3),
            "raw_linear_sum_max_abs_dev_from_1": float(f"{max(abs(r.sum() - 1) for r in raw):.1e}"),
            "rarest_type": {"true_fraction": round(float(truth[rare]), 4),
                            "mean_predicted": {m: round(v, 4) for m, v in rare_pred.items()}},
            "best": min(errs, key=lambda m: np.mean(errs[m])),
        })
    out["share_of_types_with_a_zero_count_stage"] = round(zero_share, 3)
    return out


def noiseless(w, stages, targets):
    """Exact fractions as 'counts' (1e9 cells): log-ratio and ML are exact, the raw line is not."""
    exact = np.stack([ds.composition(w, float(t)) for t in stages]) * 1e9
    res = {}
    for m in ("raw_linear_clipped", "logratio_linear_pseudo0.5", "multinomial_logit_ml"):
        f = METHODS[m]
        res[m] = float(f"{max(l1(f(stages, exact, t), ds.composition(w, t)) for t in targets):.2e}")
    return res


def run(seed=7, reps=60):
    w = ds.make_world(seed, n_types=6, comp_slope_sd=0.6)
    stages = [0.0, 1.0, 2.0, 3.0, 4.0]
    targets = [5.0, 7.0, 10.0]
    rng = np.random.default_rng(seed)
    return {"item": "124-composition-extrap", "seed": seed, "n_types": w.K,
            "training_stages": stages, "replicates": reps,
            "true_composition": {str(t): [round(float(x), 4) for x in ds.composition(w, t)]
                                 for t in [stages[-1]] + targets},
            "noiseless_max_l1": noiseless(w, stages, targets),
            "scenarios": [scenario(w, stages, n, targets, reps, rng) for n in (400, 40)]}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
