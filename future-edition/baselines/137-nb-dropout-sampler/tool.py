"""Toolkit 137: sampling count cells from predicted means, Poisson vs negative binomial.

Real single-cell counts are overdispersed. Sampling predicted cells as Poisson around a
predicted mean gives too few zeros and too little variance. A per-gene negative binomial
with dispersion fitted by the method of moments on training counts fixes most of it.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402

THETA_MAX = 1e6  # "no overdispersion detected" -> effectively Poisson


def fit_theta_mom(Y):
    """Per-gene NB dispersion by moments: var = mu + mu^2 / theta.

    Y: (n, G) counts of one homogeneous group. Returns (mu, theta)."""
    Y = np.asarray(Y, float)
    mu = Y.mean(0)
    var = Y.var(0, ddof=1)
    excess = var - mu
    theta = np.where(excess > 1e-12, mu ** 2 / np.maximum(excess, 1e-12), THETA_MAX)
    return mu, np.minimum(theta, THETA_MAX)


def sample_nb(mu, theta, rng):
    """Gamma-Poisson draw: lambda ~ Gamma(theta, mu/theta), y ~ Poisson(lambda)."""
    mu, theta = np.broadcast_arrays(np.asarray(mu, float), np.asarray(theta, float))
    lam = rng.gamma(theta, mu / theta)
    return rng.poisson(lam)


def nb_zero_fraction(mu, theta):
    """Closed form P(Y=0) = (theta / (theta + mu))^theta."""
    return (theta / (theta + mu)) ** theta


def poisson_zero_fraction(mu):
    return np.exp(-mu)


def generate(pred_mu, labels_out, rng, theta=None):
    """pred_mu: (K, G) predicted mean counts; theta: (K, G) or None for Poisson."""
    mu = pred_mu[labels_out]
    if theta is None:
        return rng.poisson(mu)
    return sample_nb(mu, theta[labels_out], rng)


def run(seed=7, n=1500, t_train=3.0, t_target=4.0, depth=1.0):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed)
    tl, tX = ds.sample_cells(w, t_train, n, rng)
    tY = ds.to_counts(tX, rng, depth)
    # truth: Poisson-lognormal counts at the target stage
    gl, gX = ds.sample_cells(w, t_target, n, rng)
    gY = ds.to_counts(gX, rng, depth)
    # predicted mean counts: the exact target means (lognormal mean exp(mu + s2/2)),
    # so the only thing being tested is the count model around the mean.
    s2 = np.array([np.diag(ds.type_cov(w, k)) for k in range(w.K)])
    pred_mu = depth * np.exp(ds.type_means(w, t_target) + s2 / 2)
    theta_hat = np.full((w.K, w.G), THETA_MAX)
    for k in range(w.K):
        m = tl == k
        if m.sum() >= 10:
            theta_hat[k] = fit_theta_mom(tY[m])[1]
    theta_true = 1.0 / np.expm1(s2)  # Poisson-lognormal: var = mu + mu^2 (e^{s2} - 1)
    gens = {"poisson": generate(pred_mu, gl, rng), "nb_mom": generate(pred_mu, gl, rng, theta_hat)}
    comp = ds.composition(w, t_target)
    k = int(np.argmax(comp))
    mk = gl == k
    zf_truth = (gY[mk] == 0).mean(0)
    var_truth = gY[mk].var(0, ddof=1)
    out = {}
    for g, Y in gens.items():
        zf = (Y[mk] == 0).mean(0)
        v = Y[mk].var(0, ddof=1)
        out[g] = {
            "zero_fraction_mean_abs_err": round(float(np.abs(zf - zf_truth).mean()), 4),
            "zero_fraction_mean_signed_err": round(float((zf - zf_truth).mean()), 4),
            "log_variance_ratio_median": round(float(np.median(np.log((v + 1e-9) / (var_truth + 1e-9)))), 4),
            "total_zero_fraction": round(float((Y == 0).mean()), 4),
        }
    out["truth"] = {"total_zero_fraction": round(float((gY == 0).mean()), 4)}
    finite = theta_hat[k] < THETA_MAX
    return {
        "item": "137-nb-dropout-sampler",
        "seed": seed,
        "main_type": k,
        "main_type_mean_count_median": round(float(np.median(pred_mu[k])), 3),
        "theta_true_median": round(float(np.median(theta_true[k])), 3),
        "theta_hat_median": round(float(np.median(theta_hat[k][finite])), 3),
        "theta_log_corr": round(float(np.corrcoef(np.log(theta_hat[k][finite]), np.log(theta_true[k][finite]))[0, 1]), 3),
        "generators": out,
        "closed_form_zero_fraction_at_theta_true_median": [
            {"mean_count": m,
             "poisson": round(float(poisson_zero_fraction(m)), 6),
             "nb": round(float(nb_zero_fraction(m, np.median(theta_true[k]))), 6)}
            for m in (0.1, 0.5, 1.0, 2.0, 5.0, 10.0)],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
