"""Toolkit 182: a glossary where every term comes with a runnable demo.

Each entry has a plain definition, a tiny NumPy demo on synthetic data, and a
check that states the property the demo is meant to show. Definitions are
general; the challenge's own definitions (site, veckit) take precedence.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _counts(rng, n=200, g=50):
    lib = rng.lognormal(0, 0.4, n)[:, None]
    mu = rng.lognormal(0, 1.0, g)[None, :]
    return rng.poisson(lib * mu)


def demo_counts_matrix(rng):
    X = _counts(rng)
    return {"shape": list(X.shape), "dtype_kind": X.dtype.kind,
            "fraction_zero": _r((X == 0).mean())}


def demo_library_size(rng):
    X = _counts(rng)
    lib = X.sum(1)
    return {"min": int(lib.min()), "median": float(np.median(lib)), "max": int(lib.max()),
            "max_over_min": _r(lib.max() / max(lib.min(), 1))}


def demo_normalisation(rng):
    X = _counts(rng).astype(float)
    cpm = 1e6 * X / X.sum(1, keepdims=True)
    L = np.log1p(cpm)
    return {"cpm_row_sums_all_1e6": bool(np.allclose(cpm.sum(1), 1e6)),
            "log1p_of_zero_is_zero": bool(np.all(L[X == 0] == 0)),
            "log1p_monotone": bool(np.all(np.diff(np.log1p(np.sort(cpm.ravel()))) >= 0))}


def demo_gene_panel(rng):
    g_all = 2000
    mu = rng.lognormal(0, 1.5, g_all)
    panel = rng.choice(g_all, 500, replace=False)
    return {"transcriptome_genes": g_all, "panel_genes": 500,
            "share_of_expected_counts_in_panel": _r(mu[panel].sum() / mu.sum())}


def demo_composition(rng):
    labels = rng.choice(4, 300, p=[0.5, 0.3, 0.15, 0.05])
    f = np.bincount(labels, minlength=4) / labels.size
    return {"fractions": [_r(v) for v in f], "sum": _r(f.sum())}


def demo_pseudobulk(rng):
    X = _counts(rng)
    groups = rng.integers(0, 3, X.shape[0])
    pb = np.stack([X[groups == k].sum(0) for k in range(3)])
    return {"pseudobulk_shape": list(pb.shape),
            "total_preserved": bool(pb.sum() == X.sum())}


def demo_log_fold_change(rng):
    a = rng.poisson(20.0, 100).mean()
    b = rng.poisson(10.0, 100).mean()
    lfc = math.log2((a + 1) / (b + 1))
    return {"mean_A": _r(a, 2), "mean_B": _r(b, 2), "log2FC_A_vs_B": _r(lfc),
            "positive_means_higher_in_A": bool(lfc > 0)}


def demo_embryonic_day(rng):
    stages = np.array([7.5, 7.75, 8.0, 8.25, 8.5])
    return {"stages": stages.tolist(),
            "gap_hours": (np.diff(stages) * 24).tolist()}


def demo_interp_vs_extrap(rng):
    train = [7.5, 8.0, 8.5]
    out = {}
    for t in (7.75, 8.75):
        out[str(t)] = "interpolation" if min(train) <= t <= max(train) else "extrapolation"
    return out


def demo_split_half(rng):
    X = rng.normal(0, 1, (400, 5))
    idx = rng.permutation(400)
    a, b = X[idx[:200]], X[idx[200:]]
    d_half = float(np.linalg.norm(a.mean(0) - b.mean(0)))
    shifted = rng.normal(0.5, 1, (200, 5))
    d_shift = float(np.linalg.norm(shifted.mean(0) - b.mean(0)))
    return {"half_vs_half": _r(d_half), "shifted_vs_half": _r(d_shift),
            "half_split_is_not_zero": bool(d_half > 0)}


def demo_floor(rng):
    d_floor, d_ceiling = 0.8, 0.2
    skill = lambda d: 50 + 50 * (d_floor - d) / (d_floor - d_ceiling)
    return {"skill_at_floor": skill(0.8), "skill_at_ceiling": skill(0.2),
            "skill_halfway": skill(0.5)}


def demo_knn(rng):
    xyz = rng.uniform(0, 100, (300, 3))
    lab = (xyz[:, 0] > 50).astype(int)
    D = np.linalg.norm(xyz[:, None] - xyz[None], axis=2)
    np.fill_diagonal(D, np.inf)
    nn = np.argsort(D, 1)[:, :10]
    same = (lab[nn] == lab[:, None]).mean()
    perm = rng.permutation(300)
    same_shuf = (lab[perm][nn] == lab[perm][:, None]).mean()
    return {"same_type_neighbours_spatial": _r(same),
            "same_type_neighbours_shuffled": _r(same_shuf)}


def demo_conditional_knockout(rng):
    n = 1000
    in_lineage = rng.random(n) < 0.3
    recombined = in_lineage & (rng.random(n) < 0.9)
    return {"lineage_fraction": _r(in_lineage.mean()),
            "recombined_fraction_of_all": _r(recombined.mean()),
            "recombined_only_inside_lineage": bool(not np.any(recombined & ~in_lineage))}


def demo_spatial_cells(rng):
    n, g = 500, 500
    xyz = rng.normal(0, [300, 150, 100], (n, 3))
    X = rng.poisson(0.3, (n, g))
    return {"expression_shape": list(X.shape), "coordinate_shape": list(xyz.shape),
            "median_counts_per_cell": float(np.median(X.sum(1)))}


GLOSSARY = [
    ("counts matrix", "Cells x genes table of non-negative integer molecule counts (UMIs for scRNA, decoded spots for MERFISH).",
     demo_counts_matrix, lambda r: r["dtype_kind"] in "iu"),
    ("library size", "Total counts in one cell. It varies between cells for technical reasons (capture, sequencing depth) and biological ones (cell size), so raw counts are not directly comparable.",
     demo_library_size, lambda r: r["max_over_min"] > 1),
    ("normalisation (CPM, log1p)", "Divide by library size and rescale (counts per million), then log(1+x) to tame the long right tail.",
     demo_normalisation, lambda r: all(r.values())),
    ("gene panel", "The fixed list of genes an assay measures. Imaging methods such as MERFISH measure a few hundred chosen genes, not the whole transcriptome.",
     demo_gene_panel, lambda r: 0 < r["share_of_expected_counts_in_panel"] < 1),
    ("cell-type composition", "Fraction of cells in each cell type. Fractions sum to 1.",
     demo_composition, lambda r: abs(r["sum"] - 1) < 1e-9),
    ("pseudobulk", "Sum (or average) counts over all cells of a group, giving one profile per group or sample.",
     demo_pseudobulk, lambda r: r["total_preserved"]),
    ("log fold change", "log2 of the ratio of two group means, usually with a pseudocount. Positive means higher in the first group.",
     demo_log_fold_change, lambda r: r["positive_means_higher_in_A"]),
    ("embryonic day (E-day)", "Mouse developmental age in days post coitum, conventionally counted from the day a mating plug is seen (often taken as E0.5). Fractional labels such as E8.25 are quarter-day steps; embryos with the same label still differ in true developmental age.",
     demo_embryonic_day, lambda r: all(abs(h - 6.0) < 1e-9 for h in r["gap_hours"])),
    ("interpolation vs extrapolation", "Predicting a stage between training stages vs beyond the last (or before the first) one.",
     demo_interp_vs_extrap, lambda r: r["7.75"] == "interpolation" and r["8.75"] == "extrapolation"),
    ("split-half ceiling", "The score obtained by comparing two random halves of the truth: a noise level that a prediction is measured against, not a hard maximum.",
     demo_split_half, lambda r: r["half_split_is_not_zero"] and r["shifted_vs_half"] > r["half_vs_half"]),
    ("floor / skill score", "A reference baseline mapped to 50 and the split-half ceiling mapped to 100 (linear in between in this demo).",
     demo_floor, lambda r: r["skill_at_floor"] == 50 and r["skill_at_ceiling"] == 100 and r["skill_halfway"] == 75),
    ("kNN neighbourhood", "The k nearest cells in space; used to describe local tissue composition.",
     demo_knn, lambda r: r["same_type_neighbours_spatial"] > r["same_type_neighbours_shuffled"]),
    ("conditional knockout", "A gene deleted only in cells of a chosen lineage, typically via Cre recombinase acting on loxP-flanked (floxed) DNA.",
     demo_conditional_knockout, lambda r: r["recombined_only_inside_lineage"]),
    ("spatial transcriptomics cell table", "Expression matrix plus a cells x 3 coordinate array (x, y, z) in a stated length unit.",
     demo_spatial_cells, lambda r: r["expression_shape"][0] == r["coordinate_shape"][0]),
]


def run(seed):
    out = []
    for i, (term, definition, demo, check) in enumerate(GLOSSARY):
        res = demo(np.random.default_rng(seed * 100 + i))
        out.append({"term": term, "definition": definition, "demo": res,
                    "property_holds": bool(check(res))})
    return {"seed": seed, "n_terms": len(out),
            "all_properties_hold": all(e["property_holds"] for e in out), "glossary": out}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
