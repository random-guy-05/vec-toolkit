"""Toolkit 158: empirical-Bayes shrinkage of per-gene effects (fold changes, perturbation shifts).

Per-gene effect estimates b_g ~ N(beta_g, s_g^2) are noisy, especially for
lowly expressed genes, and the genes with the largest |b_g| are inflated by
selection. Empirical Bayes estimates the distribution of true effects from
all genes at once and shrinks each estimate toward it:
  * normal prior N(0, tau^2): E[beta|b] = b tau^2 / (tau^2 + s^2), tau^2 by moments;
  * grid mixture prior sum_k pi_k N(0, sigma_k^2) with sigma_0 = 0 (a point
    mass at zero), weights fitted by EM (in the spirit of adaptive shrinkage),
    giving posterior means and the local false sign rate (lfsr).
"""
import argparse
import json
import math

import numpy as np

_erfc = np.vectorize(math.erfc, otypes=[float])
GRID = np.array([0.0, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6])


def phi_cdf(x):
    return 0.5 * _erfc(-np.asarray(x, float) / math.sqrt(2))


def normal_eb(b, s):
    """Normal-normal EB. Returns (posterior means, tau^2)."""
    b, s = np.asarray(b, float), np.asarray(s, float)
    tau2 = max(0.0, float(np.mean(b ** 2 - s ** 2)))
    return b * tau2 / (tau2 + s ** 2), tau2


def mixture_eb(b, s, grid=GRID, n_iter=300, tol=1e-9):
    """Scale-mixture-of-normals prior centred at 0, weights by EM on the marginal likelihood.

    Returns dict with weights, posterior_mean, lfsr, loglik trace.
    """
    b, s = np.asarray(b, float), np.asarray(s, float)
    var = grid[None, :] ** 2 + s[:, None] ** 2
    lik = np.exp(-0.5 * b[:, None] ** 2 / var) / np.sqrt(2 * math.pi * var)
    pi = np.full(grid.size, 1.0 / grid.size)
    trace = []
    for _ in range(n_iter):
        mix = lik * pi[None, :]
        tot = mix.sum(1, keepdims=True)
        trace.append(float(np.log(tot).sum()))
        w = mix / tot
        pi = w.mean(0)
        if len(trace) > 1 and trace[-1] - trace[-2] < tol:
            break
    mix = lik * pi[None, :]
    w = mix / mix.sum(1, keepdims=True)
    shrink = grid[None, :] ** 2 / var
    m_k = b[:, None] * shrink
    sd_k = np.sqrt(grid[None, :] ** 2 * s[:, None] ** 2 / var)
    safe = np.where(sd_k > 0, sd_k, 1.0)
    p_pos = np.where(sd_k > 0, phi_cdf(m_k / safe), 1.0)   # P(beta >= 0 | component)
    p_neg = np.where(sd_k > 0, phi_cdf(-m_k / safe), 1.0)  # P(beta <= 0 | component)
    lfsr = np.minimum((w * p_pos).sum(1), (w * p_neg).sum(1))
    return {"weights": pi, "posterior_mean": (w * m_k).sum(1), "lfsr": lfsr, "loglik": trace}


def simulate_effects(rng, m=2000, frac_nonzero=0.15, effect_sd=0.6):
    """Sparse true effects; standard errors vary 10x with expression level."""
    beta = np.where(rng.random(m) < frac_nonzero, rng.normal(0, effect_sd, m), 0.0)
    s = np.exp(rng.uniform(math.log(0.05), math.log(0.5), m))
    return beta, rng.normal(beta, s), s


def demo(seed=7, top=50):
    rng = np.random.default_rng(seed)
    beta, b, s = simulate_effects(rng)
    nb, tau2 = normal_eb(b, s)
    mx = mixture_eb(b, s)
    pm = mx["posterior_mean"]
    mse = lambda e: float(np.mean((e - beta) ** 2))
    idx = np.argsort(-np.abs(b))[:top]
    sel = mx["lfsr"] < 0.05
    r = lambda v: round(float(v), 4)
    return {
        "genes": int(b.size), "true_fraction_zero": r(np.mean(beta == 0)),
        "estimated_weight_on_zero": r(mx["weights"][0]),
        "mixture_weights": {str(g): r(w) for g, w in zip(GRID, mx["weights"])},
        "normal_prior_tau": r(math.sqrt(tau2)),
        "mse": {"raw": r(mse(b)), "normal_eb": r(mse(nb)), "mixture_eb": r(mse(pm))},
        f"top_{top}_by_raw_abs_effect": {
            "mean_abs_true": r(np.abs(beta[idx]).mean()),
            "mean_abs_raw": r(np.abs(b[idx]).mean()),
            "mean_abs_mixture_eb": r(np.abs(pm[idx]).mean()),
            "true_zero_among_them": int(np.sum(beta[idx] == 0))},
        "lfsr_below_0.05": {"genes": int(sel.sum()),
                            "wrong_sign_or_zero_rate": r(np.mean(np.sign(beta[sel]) != np.sign(b[sel])) if sel.any() else 0.0)},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
