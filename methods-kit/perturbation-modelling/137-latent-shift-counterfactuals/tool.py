#!/usr/bin/env python3
"""Methods Kit 137: shared latent-shift counterfactuals and when they fail.

Latent vector arithmetic predicts how an unseen cell type responds to a
perturbation: encode cells, take the average latent shift between perturbed
and control cells of the types where the perturbation was measured, add that
shift to the latent codes of the new type's control cells and decode.

    dz = mean z(perturbed, training types) - mean z(control, training types)
    x_hat = decode(encode(x_control_new) + dz)

Here the encoder and decoder are a linear PCA (z = P (x - m), x = m + P^T z),
which keeps the arithmetic exact and makes two failure modes visible:

1. type-specific responses: the shift is an average, so the part of the
   response that differs between types is lost;
2. a response outside the latent space: if the latent space is learned from
   control cells only, a response along new directions is projected away;
3. a new type that the latent space does not represent well loses part of its
   own baseline in the round trip.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def fit_pca(X, k):
    """Return (mean, components) with components of shape (k, genes)."""
    m = X.mean(0)
    _, _, Vt = np.linalg.svd(X - m, full_matrices=False)
    return m, Vt[:k]


def encode(X, pca):
    m, P = pca
    return (X - m) @ P.T


def decode(Z, pca):
    m, P = pca
    return m + Z @ P


def latent_shift_predict(ctrl_new, ctrl_train, pert_train, pca):
    """Predicted perturbed cells for the new type by latent arithmetic."""
    dz = encode(pert_train, pca).mean(0) - encode(ctrl_train, pca).mean(0)
    return decode(encode(ctrl_new, pca) + dz, pca)


def gene_space_shift_predict(ctrl_new, ctrl_train, pert_train):
    """Same idea without a latent space: add the average gene-level shift."""
    return ctrl_new + (pert_train.mean(0) - ctrl_train.mean(0))


def make_data(rng, gamma=0.0, outside=False, n_types=4, n_genes=60, n_cells=150, rank=6, noise=0.3):
    """Control and perturbed cells per type. The response of type t is
    shared + gamma * specific_t. With outside=True the shared response lives on genes that do not
    vary among control cells, so a latent space learned from controls cannot represent it."""
    U = np.linalg.qr(rng.normal(size=(n_genes, n_genes)))[0]
    basis, spare = U[:, :rank], U[:, rank:]
    type_means = rng.normal(0, 2.0, (n_types, rank)) @ basis.T
    if outside:
        shared = spare[:, :2] @ rng.normal(0, 1.5, 2)
    else:
        shared = basis @ rng.normal(0, 1.0, rank)
    shared *= 2.0 / np.linalg.norm(shared)
    specific = rng.normal(0, 1.0, (n_types, rank)) @ basis.T
    specific *= 2.0 / np.linalg.norm(specific, axis=1, keepdims=True)
    ctrl, pert, true_change = [], [], []
    for t in range(n_types):
        state = rng.normal(0, 0.7, (n_cells, rank)) @ basis.T
        base = type_means[t] + state
        d = shared + gamma * specific[t]
        ctrl.append(base + rng.normal(0, noise, (n_cells, n_genes)))
        state2 = rng.normal(0, 0.7, (n_cells, rank)) @ basis.T
        pert.append(type_means[t] + state2 + d + rng.normal(0, noise, (n_cells, n_genes)))
        true_change.append(d)
    return ctrl, pert, np.array(true_change)


def leave_one_type_out(ctrl, pert, true_change, k=8, latent_from="all"):
    """Mean relative error ||predicted mean - true perturbed mean|| / ||true change|| over held-out types,
    for the latent shift, the gene-space shift and a no-change baseline."""
    errs = {"latent_shift": [], "gene_space_shift": [], "no_change": []}
    T = len(ctrl)
    for h in range(T):
        tr = [t for t in range(T) if t != h]
        ct, pt = np.vstack([ctrl[t] for t in tr]), np.vstack([pert[t] for t in tr])
        fit_on = np.vstack(ctrl) if latent_from == "controls" else np.vstack(ctrl + [pert[t] for t in tr])
        pca = fit_pca(fit_on, k)
        truth = ctrl[h].mean(0) + true_change[h]
        scale = np.linalg.norm(true_change[h])
        preds = {"latent_shift": latent_shift_predict(ctrl[h], ct, pt, pca).mean(0),
                 "gene_space_shift": gene_space_shift_predict(ctrl[h], ct, pt).mean(0),
                 "no_change": ctrl[h].mean(0)}
        for name, p in preds.items():
            errs[name].append(np.linalg.norm(p - truth) / scale)
    return {name: _r(np.mean(v)) for name, v in errs.items()}


def run_demo(seed=7):
    rows = []
    for label, gamma, outside, latent_from in (
            ("shared response", 0.0, False, "all"),
            ("half type-specific", 0.5, False, "all"),
            ("mostly type-specific", 1.5, False, "all"),
            ("new response directions, latent from all cells", 0.0, True, "all"),
            ("new response directions, latent from controls only", 0.0, True, "controls")):
        rng = np.random.default_rng(seed)
        ctrl, pert, tc = make_data(rng, gamma=gamma, outside=outside)
        rows.append({"scenario": label, "type_specific_gamma": gamma, "latent_fit_on": latent_from,
                     "relative_error": leave_one_type_out(ctrl, pert, tc, latent_from=latent_from)})
    return {"item": "137-latent-shift-counterfactuals", "seed": seed,
            "setting": "4 cell types, 60 genes, 150 control + 150 perturbed cells per type, PCA latent k=8, leave one type out",
            "scenarios": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
