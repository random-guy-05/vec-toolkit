"""Methods Kit 154. Transcription-factor activity by regression on a prior network."""

import argparse
import json

import numpy as np


def activity(expression, prior, penalty=0.1):
    expression, prior = np.asarray(expression, float), np.asarray(prior, float)
    if expression.ndim != 2 or prior.ndim != 2 or expression.shape[1] != prior.shape[0]:
        raise ValueError("expression and prior must share their gene dimension")
    if penalty <= 0:
        raise ValueError("penalty must be positive")
    gram = prior.T @ prior + penalty * np.eye(prior.shape[1])
    return np.linalg.solve(gram, prior.T @ expression.T).T


def simulate(seed):
    rng = np.random.default_rng(seed)
    prior = np.zeros((28, 3))
    for k in range(3):
        prior[6*k:6*k + 14, k] = rng.choice([-1, 1], 14)
    latent = rng.normal(size=(100, 3))
    expression = latent @ prior.T + rng.normal(0, 0.4, (len(latent), len(prior)))
    return expression, prior, latent


def run_demo(seed):
    expression, prior, latent = simulate(seed)
    estimated = activity(expression, prior, penalty=0.5)
    corr = [np.corrcoef(a, b)[0, 1] for a, b in zip(estimated.T, latent.T)]
    return {"activity_correlation_with_planted_values": np.round(corr, 4).tolist(),
            "rmse": round(float(np.sqrt(np.mean((estimated - latent)**2))), 4)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
