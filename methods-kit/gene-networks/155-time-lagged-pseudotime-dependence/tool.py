"""Methods Kit 155. Time-lagged dependence along pseudotime for edge direction."""

import argparse
import json

import numpy as np


def lag_gain(driver, response, lag=1):
    driver, response = np.asarray(driver, float), np.asarray(response, float)
    if driver.ndim != 1 or driver.shape != response.shape or lag < 1 or len(driver) < lag + 4:
        raise ValueError("use matching series with at least four rows after lagging")
    target = response[lag:]
    base = np.column_stack((np.ones(len(target)), response[:-lag]))
    full = np.column_stack((base, driver[:-lag]))
    residual_base = target - base @ np.linalg.lstsq(base, target, rcond=None)[0]
    residual_full = target - full @ np.linalg.lstsq(full, target, rcond=None)[0]
    rss = residual_base @ residual_base
    return float(np.clip(1 - (residual_full @ residual_full) / rss, 0, 1)) if rss > 1e-12 else 0.0


def simulate(seed, n=350):
    rng = np.random.default_rng(seed)
    driver = rng.normal(size=n)
    response = rng.normal(0, 0.35, n)
    for i in range(1, n):
        response[i] += 0.8 * driver[i - 1] + 0.35 * response[i - 1]
    return driver, response


def run_demo(seed):
    driver, response = simulate(seed)
    return {"driver_to_response": round(lag_gain(driver, response), 4),
            "response_to_driver": round(lag_gain(response, driver), 4),
            "same_bin_correlation": round(float(np.corrcoef(driver, response)[0, 1]), 4)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
