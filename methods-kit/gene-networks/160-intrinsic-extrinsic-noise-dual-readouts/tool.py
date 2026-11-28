"""Methods Kit 160. Intrinsic versus extrinsic expression noise from dual reporters."""

import argparse
import json

import numpy as np


def components(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.ndim != 1 or a.shape != b.shape or len(a) < 2 or min(a.mean(), b.mean()) <= 0:
        raise ValueError("expected paired readouts with positive means")
    a, b = a / a.mean(), b / b.mean()
    covariance = np.cov(a, b, ddof=1)
    intrinsic = float(np.var(a - b, ddof=1) / 2)
    return intrinsic, float(covariance[0, 1]), float(np.trace(covariance) / 2)


def simulate(rng, n, shared_sd, independent_sd):
    common = rng.normal(0, shared_sd, (n, 1))
    return (10 + common + rng.normal(0, independent_sd, (n, 2))).T


def run_demo(seed):
    rng = np.random.default_rng(seed)
    result = {}
    for label, shared_sd in (("low_shared_variation", 0.6), ("high_shared_variation", 2)):
        within, shared, total = components(*simulate(rng, 3500, shared_sd, 1))
        result[label] = {"readout_specific": round(within, 5), "shared": round(shared, 5),
                         "total": round(total, 5)}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
