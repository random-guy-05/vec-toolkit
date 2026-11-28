"""Methods Kit 138. Flagging predicted perturbation responses that leave the data manifold."""

import argparse
import json

import numpy as np


def fit_reference(reference, rank):
    reference = np.asarray(reference, float)
    if reference.ndim != 2 or not 1 <= rank < min(reference.shape):
        raise ValueError("rank must be positive and smaller than both reference dimensions")
    mean = reference.mean(0)
    basis = np.linalg.svd(reference - mean, full_matrices=False)[2][:rank].T
    return mean, basis, (reference - mean) @ basis


def distances(model, queries):
    mean, basis, reference = model
    shifted = np.asarray(queries, float) - mean
    projected = shifted @ basis
    nearest = np.linalg.norm(projected[:, None, :] - reference, axis=2).min(axis=1)
    residual = np.linalg.norm(shifted - projected @ basis.T, axis=1)
    return nearest, residual


def run_demo(seed):
    rng = np.random.default_rng(seed)
    subspace = np.linalg.qr(rng.normal(size=(7, 3)))[0]
    reference = rng.normal(size=(200, 2)) @ subspace[:, :2].T
    query = np.stack((reference[0], 5 * subspace[:, 0], reference[0] + 3 * subspace[:, 2]))
    along, off = distances(fit_reference(reference, 2), query)
    return {label: {"nearest_in_subspace": round(float(along[j]), 4),
                    "orthogonal_residual": round(float(off[j]), 4)}
            for j, label in enumerate(("reference_row", "far_along_subspace", "departing_subspace"))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
