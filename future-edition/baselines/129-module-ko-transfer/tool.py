"""Toolkit 129: predict a knockout of gene B from a training knockout of gene A via gene modules.

The KO effect in the simulator spreads to the knocked-out gene's module. Module
membership is invisible in control cells, so this item adds one extra synthetic signal
(specimen-to-specimen co-variation of each module, generated here in tool.py) from which
modules and gene loadings can be learned. The module-aware predictor then moves the
training response onto gene B's module.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def specimen_pseudobulks(w, t, n_spec, rng, module_sd=0.4, noise_sd=0.1):
    """Synthetic control pseudobulks: each specimen gets a shared activity per module,
    loaded on the module's genes with weight w_g (the same weight the KO uses)."""
    f = rng.normal(0.0, module_sd, (n_spec, w.n_modules))
    return (ds.population_mean(w, t)[None, :] + f[:, w.module] * w.w[None, :]
            + noise_sd * rng.normal(size=(n_spec, w.G)))


def module_of(P, gene, thr=0.5):
    """Genes whose specimen correlation with `gene` exceeds thr (gene itself included)."""
    C = np.corrcoef(P.T)
    m = C[gene] > thr
    m[gene] = True
    return m


def type_effects(ctrl, ko, K):
    d = ds.type_mean_table(*ko, K) - ds.type_mean_table(*ctrl, K)
    return np.nan_to_num(d, nan=0.0)


def module_aware_predict(delta_A, A, B, P, thr=0.5):
    """Predict the K x G effect of knocking out B from the training effect of A.

    loading_g = specimen sd of gene g (proportional to w_g); per-type scale c_k fitted
    by least squares on A's module (A excluded): delta_A[k, g] ~ c_k * loading_g.
    B's module genes get c_k * loading_g; B itself gets A's average self effect."""
    load = P.std(0)
    mA, mB = module_of(P, A, thr), module_of(P, B, thr)
    fitset = mA.copy()
    fitset[A] = False
    if fitset.any():
        x = load[fitset]
        c = delta_A[:, fitset] @ x / (x @ x)
    else:
        c = np.zeros(delta_A.shape[0])
    pred = np.zeros_like(delta_A)
    pred[:, mB] = c[:, None] * load[None, mB]
    pred[:, B] = delta_A[:, A].mean()
    return pred, mA, mB


def copy_predict(delta_A):
    return delta_A.copy()


def rmse(a, b, cols=None):
    if cols is not None:
        a, b = a[:, cols], b[:, cols]
    return float(np.sqrt(((a - b) ** 2).mean()))


def pick_genes(w):
    sizes = np.bincount(w.module, minlength=w.n_modules)
    m0 = int(np.argmax(sizes))
    members = np.flatnonzero(w.module == m0)
    others = [m for m in np.argsort(-sizes) if m != m0 and sizes[m] >= 2]
    A, B_same = int(members[0]), int(members[1])
    B_diff = int(np.flatnonzero(w.module == others[0])[0])
    return A, B_same, B_diff


def run(seed=7, n=1000, t=2.0, n_spec=24, thr=0.5):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed)
    A, B_same, B_diff = pick_genes(w)
    ctrl = ds.sample_cells(w, t, n, rng)
    ko = ds.sample_cells(w, t, n, rng, ko=A)
    delta_A = type_effects(ctrl, ko, w.K)
    P = specimen_pseudobulks(w, t, n_spec, rng)
    out = {"item": "129-module-ko-transfer", "seed": seed, "train_ko_gene": A,
           "n_specimens": n_spec, "corr_threshold": thr}
    for name, B in (("same_module", B_same), ("different_module", B_diff)):
        truth = ds.ko_delta(w, B, t)
        pred, mA, mB = module_aware_predict(delta_A, A, B, P, thr)
        other = np.ones(w.G, bool)
        other[[A, B]] = False
        preds = {"zero": np.zeros_like(truth), "copy_training": copy_predict(delta_A), "module_aware": pred}
        out[name] = {
            "test_ko_gene": B,
            "effect_rmse_all_genes": {k: round(rmse(v, truth), 4) for k, v in preds.items()},
            "effect_rmse_excluding_A_B": {k: round(rmse(v, truth, other), 4) for k, v in preds.items()},
            "module_membership_accuracy": round(float(np.mean(mB == (w.module == w.module[B]))), 3),
            "predicted_self_effect": round(float(pred[:, B].mean()), 3),
            "true_self_effect": float(truth[:, B].mean()),
        }
    # how many specimens does module discovery need? (fresh draws, same world)
    sens = {}
    for m in (4, 8, 24):
        acc, err = [], []
        for _ in range(10):
            Pm = specimen_pseudobulks(w, t, m, rng)
            pred, _, mB = module_aware_predict(delta_A, A, B_diff, Pm, thr)
            acc.append(np.mean(mB == (w.module == w.module[B_diff])))
            err.append(rmse(pred, ds.ko_delta(w, B_diff, t)))
        sens[f"n_spec={m}"] = {"membership_accuracy": round(float(np.mean(acc)), 3),
                               "module_aware_rmse_different_module": round(float(np.mean(err)), 4)}
    out["specimen_count_sensitivity"] = sens
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
