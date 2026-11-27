"""Toolkit 198: reading a differential-expression table without fooling yourself.

Builds pseudobulk samples for two conditions (3 replicates each) with known
true log2 fold changes, computes the table a newcomer would compute (mean CPM
per condition, log2 fold change with a pseudocount, replicate sign agreement)
and shows three reading rules on that table:

  1. fold changes of lowly expressed genes are noisy, so the top of a raw
     |log2FC| ranking is crowded with low-count genes;
  2. the pseudocount shrinks every fold change, mostly the low-count ones,
     so always report it;
  3. filtering on expression and replicate agreement before ranking gives a
     much cleaner top list.

Formal tests (BH, power, effect-size thresholds) live in the statistics area.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def simulate_pseudobulk(rng, n_genes=600, reps=3, cells=200, frac_de=0.15, bio_sd=0.15):
    base = rng.lognormal(-1.0, 1.8, n_genes)          # mean counts per cell
    true = np.zeros(n_genes)
    de = rng.random(n_genes) < frac_de
    true[de] = rng.choice([-1, 1], de.sum()) * rng.uniform(0.8, 1.5, de.sum())
    def draw(lfc):
        f = rng.lognormal(0, bio_sd, (reps, n_genes))
        return rng.poisson(cells * base * 2.0 ** lfc * f)
    return draw(0.0), draw(true), true, de


def de_table(A, B, pseudocount=1.0):
    """A, B: samples x genes pseudobulk counts. Returns dict of arrays."""
    cpmA = 1e6 * A / A.sum(1, keepdims=True)
    cpmB = 1e6 * B / B.sum(1, keepdims=True)
    mA, mB = cpmA.mean(0), cpmB.mean(0)
    lfc = np.log2((mB + pseudocount) / (mA + pseudocount))
    pair = np.log2((cpmB + pseudocount) / (cpmA + pseudocount))
    agree = (np.sign(pair) == np.sign(lfc)[None]).mean(0)
    return {"mean_cpm": 0.5 * (mA + mB), "log2fc": lfc, "replicate_sign_agreement": agree}


def precision_at_k(order, de, k=20):
    return float(de[order[:k]].mean())


def run(seed):
    rng = np.random.default_rng(seed)
    A, B, true, de = simulate_pseudobulk(rng)
    t = de_table(A, B, 1.0)
    expr = t["mean_cpm"]
    q = np.quantile(expr, [1 / 3, 2 / 3])
    tiers = {"low": expr < q[0], "mid": (expr >= q[0]) & (expr < q[1]), "high": expr >= q[1]}
    by_tier = {}
    for name, m in tiers.items():
        by_tier[name] = {"genes": int(m.sum()),
                         "null_gene_log2fc_sd": _r(np.std(t["log2fc"][m & ~de])),
                         "de_gene_corr_with_truth": _r(np.corrcoef(t["log2fc"][m & de], true[m & de])[0, 1])
                         if (m & de).sum() > 2 else None}
    pcs = {}
    for pc in (0.1, 1.0, 10.0, 100.0):
        tt = de_table(A, B, pc)
        pcs[str(pc)] = {"median_abs_log2fc_DE_low_tier": _r(np.median(np.abs(tt["log2fc"][tiers["low"] & de]))),
                        "median_abs_log2fc_DE_high_tier": _r(np.median(np.abs(tt["log2fc"][tiers["high"] & de])))}
    raw = np.argsort(-np.abs(t["log2fc"]))
    keep = (expr >= q[0]) & (t["replicate_sign_agreement"] == 1.0)
    filt = np.argsort(-np.where(keep, np.abs(t["log2fc"]), -np.inf))
    return {"seed": seed, "genes": int(true.size), "true_de_genes": int(de.sum()),
            "by_expression_tier(pseudocount_1_cpm)": by_tier,
            "pseudocount_effect": pcs,
            "top20_precision": {"raw_abs_log2fc": _r(precision_at_k(raw, de)),
                                "filtered_expr_and_agreement": _r(precision_at_k(filt, de))},
            "top20_raw_from_low_tier": int(tiers["low"][raw[:20]].sum())}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
