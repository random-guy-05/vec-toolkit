#!/usr/bin/env python3
"""Impute missing spatial genes from a reference using measured panel genes."""

import argparse
import json

import numpy as np


def impute(reference_panel, reference_genes, spatial_panel, neighbors=10, bandwidth=1.):
    """Predict target values by Gaussian distance weighting in panel space."""
    reference_panel = np.asarray(reference_panel, dtype=float)
    reference_genes = np.asarray(reference_genes, dtype=float)
    spatial_panel = np.asarray(spatial_panel, dtype=float)
    if bandwidth <= 0 or not 1 <= neighbors <= len(reference_panel):
        raise ValueError("positive bandwidth and a valid number of neighbors are required")
    center = reference_panel.mean(axis=0)
    scale = reference_panel.std(axis=0)
    scale[scale == 0] = 1.
    source = (reference_panel - center) / scale
    query = (spatial_panel - center) / scale
    distances = np.sum((query[:, None] - source[None, :]) ** 2, axis=2)
    indices = np.argsort(distances, axis=1, kind="stable")[:, :neighbors]
    local = np.take_along_axis(distances, indices, axis=1)
    weights = np.exp(-(local - local.min(axis=1, keepdims=True)) / (2 * bandwidth ** 2))
    weights /= weights.sum(axis=1, keepdims=True)
    return np.einsum("nk,nkg->ng", weights, reference_genes[indices])


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    reference = rng.uniform(-1, 1, (500, 2))
    coords = rng.uniform(0, 1, (180, 2))
    spatial = np.column_stack((np.sin(2 * np.pi * coords[:, 0]), 2 * coords[:, 1] - 1))
    load = np.array([[1., 0.8, 0.1, -0.7], [0.1, -0.65, 1.0, -0.2]])
    target_load = np.array([[1.4, 0.2], [-0.8, 1.1]])
    ref_panel = reference @ load + rng.normal(0, 0.12, (len(reference), 4))
    spatial_panel = spatial @ load + rng.normal(0, 0.12, (len(spatial), 4))
    ref_genes = reference @ target_load + rng.normal(0, 0.1, (len(reference), 2))
    truth = spatial @ target_load
    full = impute(ref_panel, ref_genes, spatial_panel)
    small = impute(ref_panel[:, :1], ref_genes, spatial_panel[:, :1])
    baseline = ref_genes.mean(0)
    # Treat each measured gene as if absent and predict from the rest.
    held_out = []
    for gene in range(ref_panel.shape[1]):
        other = np.arange(ref_panel.shape[1]) != gene
        pred = impute(ref_panel[:, other], ref_panel[:, [gene]], spatial_panel[:, other])
        held_out.append(round(float(np.mean((pred[:, 0] - spatial_panel[:, gene]) ** 2)), 3))
    return {"item": "093-spatial-gene-imputation-reference", "seed": seed,
            "mse_two_missing_genes": {
                "reference_mean": np.round(np.mean((baseline - truth) ** 2, axis=0), 4).tolist(),
                "one_panel_gene": np.round(np.mean((small - truth) ** 2, axis=0), 4).tolist(),
                "four_panel_genes": np.round(np.mean((full - truth) ** 2, axis=0), 4).tolist()},
            "leave_one_panel_gene_out_mse": held_out}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
