"""Methods Kit 116. Hierarchical model of cells within specimens: generating specimen variation."""

import argparse
import json

import numpy as np


def variance_components(observations):
    observations = np.asarray(observations, dtype=float)
    if observations.ndim != 2 or min(observations.shape) < 2:
        raise ValueError("expected at least two specimens and two cells per specimen")
    cells = observations.shape[1]
    means = observations.mean(axis=1)
    within = observations.var(axis=1, ddof=1).mean()
    between = max(0.0, means.var(ddof=1) - within / cells)
    return float(means.mean()), float(within), float(between)


def sample(rng, specimens, cells, mean, within, between):
    offsets = rng.normal(0, np.sqrt(between), (specimens, 1))
    noise = rng.normal(0, np.sqrt(within), (specimens, cells))
    return mean + offsets + noise


def run_demo(seed):
    rng = np.random.default_rng(seed)
    source = sample(rng, 32, 40, 4, 1.0, 2.0)
    mean, within, between = variance_components(source)
    nested = sample(rng, 300, 40, mean, within, between)
    pooled = sample(rng, 300, 40, mean, within + between, 0)
    return {
        "estimated_within_variance": round(within, 3),
        "estimated_between_variance": round(between, 3),
        "intraclass_correlation": round(between / (within + between), 3),
        "hierarchical_specimen_mean_variance": round(float(nested.mean(1).var()), 3),
        "independent_specimen_mean_variance": round(float(pooled.mean(1).var()), 3),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
