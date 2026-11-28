#!/usr/bin/env python3
"""Extract interfaces between labeled domains from a rectangular tissue grid."""

import argparse
import json

import numpy as np


def interfaces(labels, spacing=(1., 1.)):
    """Return physical edge midpoints, sorted type pairs and lengths."""
    labels = np.asarray(labels)
    dy, dx = spacing
    if labels.ndim != 2 or min(dx, dy) <= 0:
        raise ValueError("provide a 2D label grid and positive spacing")
    r1, c1 = np.nonzero(labels[:, :-1] != labels[:, 1:])
    r2, c2 = np.nonzero(labels[:-1, :] != labels[1:, :])
    centers = np.vstack((np.column_stack((r1 * dy, (c1 + 0.5) * dx)),
                         np.column_stack(((r2 + 0.5) * dy, c2 * dx))))
    pairs = np.vstack((np.column_stack((labels[r1, c1], labels[r1, c1 + 1])),
                       np.column_stack((labels[r2, c2], labels[r2 + 1, c2]))))
    lengths = np.r_[np.full(len(r1), dy), np.full(len(r2), dx)]
    return centers, np.sort(pairs, axis=1), lengths


def contact_lengths(labels, spacing=(1., 1.)):
    """Summarise the length of the internal border for each unordered pair."""
    _, pairs, lengths = interfaces(labels, spacing)
    return {tuple(pair): float(lengths[np.all(pairs == pair, axis=1)].sum())
            for pair in np.unique(pairs, axis=0)}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    rows, cols = np.indices((32, 40))
    boundary = 19 + np.round(3 * np.sin(rows / 4))
    labels = (cols > boundary).astype(int)
    labels[4:9, 27:34] = 2
    noisy = labels.copy()
    flip = rng.random(labels.shape) < 0.035
    noisy[flip] = (noisy[flip] + 1) % 3
    spacing = (0.8, 0.5)
    return {"item": "096-domain-interfaces", "seed": seed, "grid_spacing_yx": list(spacing),
            "clean_interface_length": {f"{a}|{b}": round(v, 3) for (a, b), v in contact_lengths(labels, spacing).items()},
            "noisy_interface_length": {f"{a}|{b}": round(v, 3) for (a, b), v in contact_lengths(noisy, spacing).items()}}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
