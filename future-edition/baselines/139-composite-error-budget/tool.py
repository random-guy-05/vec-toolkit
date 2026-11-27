"""Toolkit 139: error budget of a composite KO prediction (temporal control + transferred effect).

When the target is a knockout at a stage where no control was measured, the prediction is
two baselines stacked: predicted control type means (copy-last or a linear trend) plus a
KO effect transferred from another stage. With e1 = control error and e2 = effect error,
||e1 + e2||^2 = ||e1||^2 + ||e2||^2 + 2 <e1, e2> exactly, so the error can be attributed.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def wip(a, b, p):
    """Composition-weighted inner product: sum_k p_k mean_g a_kg b_kg."""
    return float((np.asarray(p) * (a * b).mean(1)).sum())


def decompose(e1, e2, p):
    """Exact split of the weighted squared error of e1 + e2."""
    c, e, x = wip(e1, e1, p), wip(e2, e2, p), 2 * wip(e1, e2, p)
    return {"total": wip(e1 + e2, e1 + e2, p), "control": c, "effect": e, "cross": x}


def copy_last_means(train, K):
    return np.nan_to_num(ds.type_mean_table(*train[max(train)], K))


def linear_trend_means(train, K, t_star):
    """Per-type, per-gene least-squares line through the stage type means."""
    stages = np.array(sorted(train), float)
    M = np.array([ds.type_mean_table(*train[s], K) for s in sorted(train)])  # S x K x G
    out = np.zeros(M.shape[1:])
    for k in range(K):
        ok = ~np.isnan(M[:, k, 0])
        if ok.sum() >= 2:
            A = np.c_[np.ones(ok.sum()), stages[ok]]
            coef, *_ = np.linalg.lstsq(A, M[ok, k], rcond=None)
            out[k] = coef[0] + coef[1] * t_star
        elif ok.any():
            out[k] = M[ok, k][-1]
    return out


def type_effects(ctrl, ko, K):
    return np.nan_to_num(ds.type_mean_table(*ko, K) - ds.type_mean_table(*ctrl, K))


def run(seed=7, n=800, stages=(0, 1, 2, 3), t_ko=2, horizons=(1, 2, 3, 4)):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed)
    K = w.K
    gene = int(np.argmax(w.a.mean(0)))
    train = {s: ds.sample_cells(w, float(s), n, rng) for s in stages}
    ko_tr = ds.sample_cells(w, float(t_ko), n, rng, ko=gene)
    d_hat = type_effects(train[t_ko], ko_tr, K)
    out = {"item": "139-composite-error-budget", "seed": seed, "ko_gene": gene,
           "control_stages": list(stages), "ko_training_stage": t_ko, "by_horizon": {}}
    for h in horizons:
        t = float(max(stages) + h)
        p = ds.composition(w, t, gene)
        e2 = d_hat - ds.ko_delta(w, gene, t)
        row = {}
        for name, ctrl_hat in (("copy_last", copy_last_means(train, K)),
                               ("linear_trend", linear_trend_means(train, K, t))):
            e1 = ctrl_hat - ds.type_means(w, t)
            d = decompose(e1, e2, p)
            row[name] = {k: round(v, 5) for k, v in d.items()}
            row[name]["identity_gap"] = abs(d["total"] - d["control"] - d["effect"] - d["cross"])
            row[name]["dominant"] = "control" if d["control"] > d["effect"] else "effect"
            row[name]["cos_e1_e2"] = round(d["cross"] / 2 / np.sqrt(max(d["control"] * d["effect"], 1e-30)), 3)
        out["by_horizon"][f"h={h}"] = row
    # effect error split: estimation noise (vs truth at training stage) vs stage drift of the effect
    t_far = float(max(stages) + max(horizons))
    out["effect_error_parts_at_max_h"] = {
        "estimation_noise_rms": round(float(np.sqrt(((d_hat - ds.ko_delta(w, gene, float(t_ko))) ** 2).mean())), 4),
        "stage_drift_rms": round(float(np.sqrt(((ds.ko_delta(w, gene, float(t_ko))
                                                 - ds.ko_delta(w, gene, t_far)) ** 2).mean())), 4),
    }
    out["shared_control_cross_term"] = shared_control_experiment(w, gene, stages, t_ko, n, rng)
    return out


def shared_control_experiment(w, gene, stages, t_ko, n, rng, h=2, reps=40):
    """Cross term 2<e1, e2> (linear-trend control error x effect error) averaged over
    replicates, when the effect's control sample is (a) the same stage-t_ko sample the trend
    uses, or (b) an independent control sample. Shared noise eps enters e1 with weight
    +lambda (the regression weight of stage t_ko at the target) and e2 with weight -1, so
    E[cross_a] - E[cross_b] = -2 lambda sum_k p_k mean_g Var(eps_kg), Var = cov_kgg / n_k."""
    K = w.K
    t = float(max(stages) + h)
    p = ds.composition(w, t, gene)
    cross = {"shared": [], "independent": []}
    for _ in range(reps):
        train = {s: ds.sample_cells(w, float(s), n, rng) for s in stages}
        ko_tr = ds.sample_cells(w, float(t_ko), n, rng, ko=gene)
        indep = ds.sample_cells(w, float(t_ko), n, rng)
        e1 = linear_trend_means(train, K, t) - ds.type_means(w, t)
        for name, ctrl in (("shared", train[t_ko]), ("independent", indep)):
            e2 = type_effects(ctrl, ko_tr, K) - ds.ko_delta(w, gene, t)
            cross[name].append(decompose(e1, e2, p)["cross"])
    s = np.asarray(sorted(stages), float)
    lam = 1 / len(s) + (t - s.mean()) * (t_ko - s.mean()) / ((s - s.mean()) ** 2).sum()
    nk = n * ds.composition(w, float(t_ko))
    var = np.array([np.diag(ds.type_cov(w, k)).mean() / nk[k] for k in range(K)])
    cf = -2 * lam * float((p * var).sum())
    diff = np.asarray(cross["shared"]) - np.asarray(cross["independent"])
    return {"horizon": h, "replicates": reps, "trend_weight_of_ko_stage": round(float(lam), 3),
            "mean_cross_shared_control": round(float(np.mean(cross["shared"])), 6),
            "mean_cross_independent_control": round(float(np.mean(cross["independent"])), 6),
            "measured_difference": round(float(diff.mean()), 6),
            "difference_standard_error": round(float(diff.std(ddof=1) / np.sqrt(reps)), 6),
            "closed_form_difference": round(cf, 6)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
