"""Methods Kit 176 — Organ size control by negative feedback on proliferation."""
import argparse
import json

import numpy as np


def equilibrium(max_growth, death, feedback_scale, hill):
    """Positive fixed point for Hill suppression of proliferation."""
    if not 0 < death < max_growth or min(feedback_scale, hill) <= 0:
        raise ValueError("positive equilibrium requires 0 < death < max_growth and positive scales")
    return feedback_scale * (max_growth / death - 1) ** (1 / hill)


def growth_trajectory(initial, max_growth, death, feedback_scale, hill, dt, steps):
    """Integrate the log-population by fourth-order Runge–Kutta."""
    if min(initial, dt, feedback_scale, hill) <= 0 or min(max_growth, death) < 0:
        raise ValueError("use positive scales and nonnegative rates")
    log_population = np.log(initial)
    log_scale = np.log(feedback_scale)

    def rate(log_n):
        exponent = np.clip(hill * (log_n - log_scale), -700, 700)
        return max_growth / (1 + np.exp(exponent)) - death

    history = [log_population]
    for _ in range(steps):
        k1 = rate(log_population)
        k2 = rate(log_population + dt * k1 / 2)
        k3 = rate(log_population + dt * k2 / 2)
        k4 = rate(log_population + dt * k3)
        log_population += dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        history.append(log_population)
    return np.exp(history)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    params = dict(max_growth=0.75, death=0.25, feedback_scale=500, hill=2.0)
    fixed_point = equilibrium(**params)
    starts = [fixed_point * rng.uniform(0.15, 0.4), fixed_point * rng.uniform(1.5, 2.0)]
    curves = [growth_trajectory(value, **params, dt=0.25, steps=160) for value in starts]
    return {"seed": seed, "equilibrium": round(fixed_point, 2),
            "population_at_time_0_10_40": [curve[[0, 40, 160]].round(2).tolist() for curve in curves]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
