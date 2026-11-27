"""Toolkit 200: a newcomer FAQ where every answer is a runnable check.

Each entry pairs a common first-week question with a short answer and a tiny
synthetic experiment whose numbers back the answer up. `answer_holds` is the
property the answer claims, tested on that run. All data are invented; the
toy distances are not the challenge's metrics (see veckit for those).

Questions about rules, dates, file formats, cell limits and quotas are NOT
answered here: those are set by the organisers and can change, so read the
official site (virtualembryo.ai/challenge).
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


# ---- small helpers (usable on your own arrays) ------------------------------

def mean_profile_distance(A, B):
    """RMS difference of per-feature means of two cells x features arrays."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    return float(np.sqrt(np.mean((A.mean(0) - B.mean(0)) ** 2)))


def log_cpm(X, scale=1e4):
    X = np.asarray(X, float)
    return np.log1p(scale * X / np.maximum(X.sum(1, keepdims=True), 1e-12))


def align_genes(X, genes, target_genes):
    """Reorder columns of X (named `genes`) to `target_genes`; raise if any is missing."""
    pos = {g: i for i, g in enumerate(genes)}
    missing = [g for g in target_genes if g not in pos]
    if missing:
        raise KeyError(f"{len(missing)} target genes missing, e.g. {missing[:3]}")
    return np.asarray(X)[:, [pos[g] for g in target_genes]]


def expected_sq_mean_distance(sigma2, n1, n2):
    """E[mean over features of (mean_a - mean_b)^2] for two independent samples
    of the same population with per-feature variance sigma2: sigma2 (1/n1 + 1/n2)."""
    return float(sigma2 * (1.0 / n1 + 1.0 / n2))


def binom_tail(n, p, m):
    """P(X >= m) for X ~ Binomial(n, p), summed in log space."""
    if m <= 0:
        return 1.0
    lp, lq = math.log(p), math.log1p(-p)
    below = 0.0
    for k in range(min(m, n + 1)):
        below += math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * lp + (n - k) * lq)
    return max(0.0, 1.0 - below)


def cells_needed(p, m, conf=0.95, n_max=10 ** 6):
    """Smallest n with P(at least m cells of a type with frequency p) >= conf."""
    lo, hi = m, m
    while binom_tail(hi, p, m) < conf:
        hi *= 2
        if hi > n_max:
            raise ValueError("n_max exceeded")
    while lo < hi:  # binom_tail is increasing in n
        mid = (lo + hi) // 2
        if binom_tail(mid, p, m) >= conf:
            hi = mid
        else:
            lo = mid + 1
    return lo


def pairwise_distance_quantiles(xyz, q=(0.1, 0.5, 0.9)):
    D = np.sqrt(((xyz[:, None, :] - xyz[None]) ** 2).sum(2))
    iu = np.triu_indices(len(xyz), 1)
    return np.quantile(D[iu], q)


def voxel_dice(a, b, voxel):
    """Dice overlap of occupied voxels in a FIXED frame (no alignment)."""
    va = {tuple(v) for v in np.floor(a / voxel).astype(int)}
    vb = {tuple(v) for v in np.floor(b / voxel).astype(int)}
    return 2.0 * len(va & vb) / (len(va) + len(vb))


def random_rotation(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] = -q[:, 0]
    return q


def _counts(rng, n, g=40, depth=300.0):
    prof = rng.dirichlet(np.full(g, 0.5))
    lib = rng.lognormal(math.log(depth), 0.3, n)
    return rng.poisson(lib[:, None] * prof[None, :]), prof


# ---- FAQ entries -------------------------------------------------------------

def faq_cell_order(rng):
    n = 600
    xyz = rng.uniform(0, 100, (n, 3))
    X = rng.poisson(np.exp(0.03 * xyz[:, [0]] + rng.normal(0, 0.2, (n, 5))))
    truth = rng.poisson(np.exp(0.03 * rng.uniform(0, 100, (n, 1)) + rng.normal(0, 0.2, (n, 5))))
    p = rng.permutation(n)
    corr = lambda e, c: float(np.corrcoef(np.log1p(e[:, 0]), c[:, 0])[0, 1])
    return {"toy_distance_original": _r(mean_profile_distance(X, truth), 8),
            "toy_distance_rows_permuted_together": _r(mean_profile_distance(X[p], truth), 8),
            "gene0_vs_x_correlation_paired": _r(corr(X, xyz)),
            "gene0_vs_x_correlation_after_shuffling_xyz_only": _r(corr(X, xyz[p]))}


def holds_cell_order(e):
    return (e["toy_distance_original"] == e["toy_distance_rows_permuted_together"]
            and e["gene0_vs_x_correlation_paired"] > 0.5
            and abs(e["gene0_vs_x_correlation_after_shuffling_xyz_only"]) < 0.2)


def faq_gene_order(rng):
    X, _ = _counts(rng, 500)
    genes = [f"g{i:02d}" for i in range(X.shape[1])]
    truth, pred = X[:250], X[250:]
    perm = rng.permutation(len(genes))
    pred_shuffled, genes_shuffled = pred[:, perm], [genes[i] for i in perm]
    L = lambda A: log_cpm(A)
    try:
        align_genes(pred_shuffled, genes_shuffled[:-1], genes)
        caught = False
    except KeyError:
        caught = True
    return {"distance_same_order": _r(mean_profile_distance(L(pred), L(truth))),
            "distance_columns_shuffled_unnoticed": _r(mean_profile_distance(L(pred_shuffled), L(truth))),
            "distance_after_align_by_name": _r(mean_profile_distance(
                L(align_genes(pred_shuffled, genes_shuffled, genes)), L(truth))),
            "missing_gene_raises": caught}


def holds_gene_order(e):
    return (e["distance_after_align_by_name"] == e["distance_same_order"]
            and e["distance_columns_shuffled_unnoticed"] > 3 * e["distance_same_order"]
            and e["missing_gene_raises"])


def faq_depth(rng):
    n, g = 800, 40
    prof = rng.dirichlet(np.full(g, 0.5))
    lib = rng.lognormal(math.log(300.0), 0.3, n)
    truth = rng.poisson(lib[:, None] * prof)
    same = rng.poisson(lib[:, None] * prof)
    deep = rng.poisson(2 * lib[:, None] * prof)
    raw = lambda A: np.log1p(A)
    return {"exact_x2_scaling_changes_log_cpm": _r(np.max(np.abs(log_cpm(2 * same) - log_cpm(same))), 12),
            "raw_log1p_distance": {"same_depth": _r(mean_profile_distance(raw(same), raw(truth))),
                                   "double_depth": _r(mean_profile_distance(raw(deep), raw(truth)))},
            "log_cpm_distance": {"same_depth": _r(mean_profile_distance(log_cpm(same), log_cpm(truth))),
                                 "double_depth": _r(mean_profile_distance(log_cpm(deep), log_cpm(truth)))},
            "fraction_zero": {"truth": _r((truth == 0).mean()), "double_depth": _r((deep == 0).mean())}}


def holds_depth(e):
    raw, cpm = e["raw_log1p_distance"], e["log_cpm_distance"]
    return (e["exact_x2_scaling_changes_log_cpm"] < 1e-9
            and raw["double_depth"] > 5 * raw["same_depth"]
            and cpm["double_depth"] > cpm["same_depth"]
            and e["fraction_zero"]["double_depth"] < e["fraction_zero"]["truth"])


def faq_noise_floor(rng, g=30, reps=300):
    out = {}
    for n1, n2 in ((200, 200), (2000, 200), (2000, 2000)):
        d2 = [mean_profile_distance(rng.normal(0, 1, (n1, g)), rng.normal(0, 1, (n2, g))) ** 2
              for _ in range(reps)]
        out[f"{n1}_vs_{n2}"] = {"simulated_mean_sq": _r(np.mean(d2), 6),
                                "closed_form": _r(expected_sq_mean_distance(1.0, n1, n2), 6)}
    return out


def holds_noise_floor(e):
    ok = all(abs(v["simulated_mean_sq"] / v["closed_form"] - 1) < 0.1 for v in e.values())
    return ok and e["2000_vs_200"]["closed_form"] > 0.5 * e["200_vs_200"]["closed_form"]


def faq_rare_type(rng, p=0.01, m=10, conf=0.95):
    n = cells_needed(p, m, conf)
    sims = rng.binomial(n, p, 20000)
    return {"type_frequency": p, "min_cells_wanted": m, "confidence": conf,
            "cells_needed": n, "naive_m_over_p": int(round(m / p)),
            "closed_form_P_at_n": _r(binom_tail(n, p, m)),
            "monte_carlo_P_at_n": _r(np.mean(sims >= m)),
            "P_at_naive_n": _r(binom_tail(int(round(m / p)), p, m))}


def holds_rare_type(e):
    return (e["cells_needed"] > e["naive_m_over_p"]
            and abs(e["monte_carlo_P_at_n"] - e["closed_form_P_at_n"]) < 0.01
            and e["P_at_naive_n"] < 0.6)


def faq_rigid_motion(rng, n=500, voxel=20.0):
    xyz = rng.normal(0, [150.0, 80.0, 60.0], (n, 3))
    truth = xyz + rng.normal(0, 3.0, xyz.shape)
    moved = xyz @ random_rotation(rng).T + np.array([40.0, -25.0, 10.0])
    q0, q1 = pairwise_distance_quantiles(xyz), pairwise_distance_quantiles(moved)
    return {"pairwise_distance_quantiles_10_50_90": [_r(v, 2) for v in q0],
            "after_rotation_and_shift": [_r(v, 2) for v in q1],
            "fixed_frame_voxel_dice_vs_truth": {"original": _r(voxel_dice(xyz, truth, voxel)),
                                                "rotated_and_shifted": _r(voxel_dice(moved, truth, voxel))}}


def holds_rigid_motion(e):
    same = np.allclose(e["pairwise_distance_quantiles_10_50_90"], e["after_rotation_and_shift"], atol=0.02)
    d = e["fixed_frame_voxel_dice_vs_truth"]
    return bool(same and d["rotated_and_shifted"] < d["original"] - 0.1)


def _toy_local_score(seed, X_pred, X_truth, sub=300):
    r = np.random.default_rng(seed)
    a = X_pred[r.choice(len(X_pred), sub, replace=False)]
    b = X_truth[r.choice(len(X_truth), sub, replace=False)]
    return mean_profile_distance(log_cpm(a), log_cpm(b))


def faq_seed_variance(rng, n_seeds=20):
    X, _ = _counts(rng, 3000)
    pred, truth = X[:1500], X[1500:]
    scores = [_toy_local_score(s, pred, truth) for s in range(n_seeds)]
    return {"same_seed_twice_identical": _toy_local_score(3, pred, truth) == _toy_local_score(3, pred, truth),
            "toy_score_over_seeds": {"mean": _r(np.mean(scores)), "sd": _r(np.std(scores, ddof=1)),
                                     "min": _r(min(scores)), "max": _r(max(scores))},
            "max_over_min": _r(max(scores) / min(scores), 3)}


def holds_seed_variance(e):
    return e["same_seed_twice_identical"] and e["toy_score_over_seeds"]["sd"] > 0 and e["max_over_min"] > 1.1


def faq_log_of_mean(rng):
    X, _ = _counts(rng, 2000)
    L = np.log1p(X)
    mean_of_log, log_of_mean = L.mean(0), np.log1p(X.mean(0))
    gap = log_of_mean - mean_of_log
    return {"genes": int(X.shape[1]),
            "genes_where_mean_of_log_below_log_of_mean": int(np.sum(mean_of_log <= log_of_mean + 1e-12)),
            "gap_median": _r(np.median(gap)), "gap_max": _r(gap.max())}


def holds_log_of_mean(e):
    return e["genes_where_mean_of_log_below_log_of_mean"] == e["genes"] and e["gap_median"] > 0


FAQ = [
    {"id": "Q1", "question": "Does the order of cells (rows) in my prediction matter?",
     "answer": "Not for comparisons of whole populations, which ignore row order. It matters a lot that each "
               "row's expression and coordinates stay together: shuffle one without the other and the "
               "spatial pattern is gone.",
     "see_also": [], "run": faq_cell_order, "holds": holds_cell_order},
    {"id": "Q2", "question": "Do my gene columns have to be in the same order as the reference?",
     "answer": "Yes, unless the scorer matches by name. Never rely on position: align columns by gene name "
               "and fail loudly if a gene is missing.",
     "see_also": ["io area (gene-panel harmonisation)"], "run": faq_gene_order, "holds": holds_gene_order},
    {"id": "Q3", "question": "My cells have more counts per cell than the real data. Does that matter?",
     "answer": "Usually. Comparisons on raw counts move a lot. Per-cell normalisation removes an exact "
               "rescaling, but real extra depth also fills in zeros, so even normalised profiles shift. "
               "Match depth to the target when you can.",
     "see_also": [], "run": faq_depth, "holds": holds_depth},
    {"id": "Q4", "question": "Why is a perfect model not at distance zero from the truth?",
     "answer": "Both the prediction and the truth are finite samples. For a mean-based distance the expected "
               "squared value is sigma^2 (1/n_pred + 1/n_truth); a bigger prediction cannot remove the "
               "truth's own share.",
     "see_also": ["182 glossary: split-half ceiling"], "run": faq_noise_floor, "holds": holds_noise_floor},
    {"id": "Q5", "question": "How many cells do I need before a rare cell type shows up reliably?",
     "answer": "More than m/p. For a 1% type and at least 10 cells with 95% probability, the binomial tail "
               "gives the number; m/p only gives about even odds.",
     "see_also": ["193 mistakes: rare-type loss"], "run": faq_rare_type, "holds": holds_rare_type},
    {"id": "Q6", "question": "Does it matter if my 3D coordinates are rotated or shifted?",
     "answer": "Shape summaries built from distances between cells do not change. Anything compared in a "
               "fixed frame (voxel occupancy, positions) does. Check which kind your metric is.",
     "see_also": ["geometry area (alignment, axis signs)", "195 anatomical axes"],
     "run": faq_rigid_motion, "holds": holds_rigid_motion},
    {"id": "Q7", "question": "Why do I get a different local score every time I run my pipeline?",
     "answer": "Random subsampling and sampling steps. Fix the seed to make runs repeatable, then report the "
               "mean and spread over several seeds, and compare methods on the same seeds.",
     "see_also": ["statistics area (seed variance)"], "run": faq_seed_variance, "holds": holds_seed_variance},
    {"id": "Q8", "question": "Is the mean of log-expression the same as the log of mean expression?",
     "answer": "No. Because log is concave, the mean of log1p(x) is always at most log1p(mean x) (Jensen's "
               "inequality). Say which one you average, especially when you mix or interpolate stages.",
     "see_also": [], "run": faq_log_of_mean, "holds": holds_log_of_mean},
]

NOT_ANSWERED_HERE = [
    "rules, eligibility and team policies",
    "deadlines and phase dates",
    "file formats, required fields and cell limits",
    "submission quotas and how scores are released",
    "the official metric definitions (see veckit)",
]


def run(seed, only=None):
    entries = []
    for i, q in enumerate(FAQ):
        if only and q["id"] != only:
            continue
        ev = q["run"](np.random.default_rng(seed * 100 + i))
        entries.append({"id": q["id"], "question": q["question"], "answer": q["answer"],
                        "evidence": ev, "answer_holds": bool(q["holds"](ev)), "see_also": q["see_also"]})
    return {"seed": seed, "n_questions": len(entries),
            "all_answers_hold": all(e["answer_holds"] for e in entries),
            "faq": entries,
            "not_answered_here_check_official_site": NOT_ANSWERED_HERE}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--question", default=None, help="run one entry, e.g. Q5")
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed, a.question), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
