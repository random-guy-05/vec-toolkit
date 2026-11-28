"""Methods Kit 119. Gibbs sampling for a Dirichlet-multinomial composition model."""

import argparse
import json

import numpy as np


from math import lgamma


def log_evidence(counts, concentration):
    # The multinomial coefficient is shared across all components.
    return (lgamma(sum(concentration)) - lgamma(sum(concentration) + sum(counts))
            + sum(lgamma(a + x) - lgamma(a) for a, x in zip(concentration, counts)))


def label_probability(log_likelihood, other_labels, prior):
    log_weight = log_likelihood + np.log(other_labels + prior)
    weights = np.exp(log_weight - log_weight.max())
    return weights / weights.sum()


def gibbs(counts, concentration, prior, rng, draws=250, burn=80):
    counts, concentration, prior = map(np.asarray, (counts, concentration, prior))
    if (counts.ndim != 2 or prior.ndim != 1 or not prior.size
            or concentration.shape != (prior.size, counts.shape[1])):
        raise ValueError("use matching counts, component concentrations and prior weights")
    if np.any(~np.isfinite(counts)) or np.any(counts < 0) or np.any(counts != np.floor(counts)):
        raise ValueError("counts must be finite nonnegative integers")
    components = len(prior)
    if (not np.all(np.isfinite(concentration) & (concentration > 0))
            or not np.all(np.isfinite(prior) & (prior > 0)) or draws < 1 or burn < 0):
        raise ValueError("positive concentrations and draw count are required")
    evidence = np.array([[log_evidence(row, alpha) for alpha in concentration] for row in counts])
    labels = rng.integers(components, size=len(counts))
    sizes = np.bincount(labels, minlength=components)
    frequency = np.zeros(evidence.shape)
    for sweep in range(draws + burn):
        for i in rng.permutation(len(counts)):
            sizes[labels[i]] -= 1
            probability = label_probability(evidence[i], sizes, prior)
            labels[i] = rng.choice(components, p=probability)
            sizes[labels[i]] += 1
        if sweep >= burn:
            frequency[np.arange(len(counts)), labels] += 1
    return frequency / draws


def run_demo(seed):
    rng = np.random.default_rng(seed)
    alpha = np.array([[15, 3, 2], [2, 5, 13]])
    labels = rng.choice(2, 30, p=[0.65, 0.35])
    counts = np.array([rng.multinomial(35, rng.dirichlet(alpha[k])) for k in labels])
    posterior = gibbs(counts, alpha, [2, 2], rng)
    return {
        "posterior_component_prevalence": posterior.mean(0).round(3).tolist(),
        "recovery_fraction": round(float(np.mean(posterior.argmax(1) == labels)), 3),
        "first_five_component_probabilities": posterior[:5].round(3).tolist(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
