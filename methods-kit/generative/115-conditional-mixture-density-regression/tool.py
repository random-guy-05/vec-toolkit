"""Methods Kit 115. Mixture density networks for conditional outputs with several modes."""

import argparse
import json

import numpy as np


def sigmoid(logit):
    return 1 / (1 + np.exp(-np.clip(logit, -45, 45)))


def posterior(design, y, gate, coef, variance):
    logit = design @ gate
    log_gate = np.column_stack((-np.logaddexp(0, logit), -np.logaddexp(0, -logit)))
    residual = y[:, None] - design @ coef
    log_density = log_gate - 0.5 * (np.log(2 * np.pi * variance) + residual**2 / variance)
    log_total = np.logaddexp(log_density[:, 0], log_density[:, 1])
    return np.exp(log_density - log_total[:, None]), log_total


def fit(x, y, iterations=50):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if x.ndim != 1 or y.shape != x.shape or len(x) < 4:
        raise ValueError("expected at least four paired scalar observations")
    design = np.column_stack((np.ones(len(x)), x))
    q = np.quantile(y, [0.25, 0.75])
    coef = np.vstack((q, np.zeros(2)))
    variance = np.full(2, max(y.var() / 4, 1e-4))
    gate = np.zeros(2)
    history = []
    for _ in range(iterations):
        resp, log_density = posterior(design, y, gate, coef, variance)
        history.append(float(log_density.mean()))
        for k in range(2):
            weight = resp[:, k]
            sqrt_weight = np.sqrt(weight)
            coef[:, k] = np.linalg.lstsq(design * sqrt_weight[:, None], y * sqrt_weight,
                                         rcond=None)[0]
            residual = y - design @ coef[:, k]
            variance[k] = max(weight @ (residual**2) / max(weight.sum(), 1e-12), 1e-4)
        for _ in range(8):
            prob = sigmoid(design @ gate)
            weights = prob * (1 - prob)
            curvature = design.T @ (weights[:, None] * design)
            step = np.linalg.solve(curvature + 1e-8 * np.eye(2), design.T @ (resp[:, 1] - prob))
            gate += step / max(1, np.linalg.norm(step))
    return gate, coef, variance, np.array(history)


def simulate(seed, n):
    rng = np.random.default_rng(seed)
    x = rng.uniform(-1, 1, n)
    branch = rng.random(n) < sigmoid(3 * x)
    return x, np.where(branch, 2 - x / 3, -2 + x / 2) + rng.normal(0, 0.3, n)


def run_demo(seed):
    x, y = simulate(seed, 900)
    gate, coef, _, history = fit(x, y)
    prob = sigmoid(np.column_stack((np.ones(3), [-1, 0, 1])) @ gate)
    return {
        "component_means_at_zero": coef[0].round(3).tolist(),
        "mixture_mean_at_zero": round(float(coef[0] @ [1 - prob[1], prob[1]]), 3),
        "right_component_probability": prob.round(3).tolist(),
        "initial_log_likelihood": round(history[0], 3),
        "final_log_likelihood": round(history[-1], 3),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
