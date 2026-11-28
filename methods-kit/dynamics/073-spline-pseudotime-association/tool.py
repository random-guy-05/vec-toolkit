"""Testing expression association with pseudotime using splines."""

import argparse
import json

import numpy as np

def spline_design(time, knots):
    """Continuous cubic regression spline with truncated power basis."""
    time = np.asarray(time, dtype=float)
    knots = np.asarray(knots, dtype=float)
    return np.column_stack([np.ones(len(time)), time, time ** 2, time ** 3,
                            np.maximum(time[:, None] - knots[None, :], 0) ** 3])


def association(time, expression, rng, n_permutations=199):
    """Fit expression and test each gene against a constant via row permutations."""
    time = np.asarray(time, dtype=float)
    y = np.asarray(expression, dtype=float)
    if time.ndim != 1 or y.ndim != 2 or len(time) != len(y) or n_permutations < 1:
        raise ValueError("provide a time vector, a cell-by-gene matrix and positive permutation count")
    span = np.ptp(time)
    if span == 0:
        raise ValueError("time must vary")
    scaled = (time - time.min()) / span
    knots = np.unique(np.quantile(scaled, [0.25, 0.5, 0.75]))
    basis = spline_design(scaled, knots)
    projection = np.linalg.pinv(basis)

    def explained(values):
        residual = values - basis @ (projection @ values)
        total = np.sum((values - values.mean(axis=0)) ** 2, axis=0)
        return np.clip(1 - np.sum(residual ** 2, axis=0) / np.where(total == 0, 1, total), 0, 1) * (total > 0)

    observed = explained(y)
    exceedances = np.ones(y.shape[1], dtype=int)
    for _ in range(n_permutations):
        exceedances += explained(rng.permutation(y, axis=0)) >= observed - 1e-12
    return basis @ (projection @ y), observed, exceedances / (n_permutations + 1)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    t = np.sort(rng.random(100))
    y = np.column_stack([t, np.exp(-((t - 0.55) / 0.15) ** 2), np.zeros(len(t))])
    y += rng.normal(0, 0.15, y.shape)
    _, r2, p = association(t, y, rng)
    return {"seed": seed, "genes": ["increasing", "transient", "independent"],
            "variance_explained": r2.round(3).tolist(), "permutation_p": p.tolist()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
