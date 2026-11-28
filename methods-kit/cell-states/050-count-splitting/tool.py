#!/usr/bin/env python3
"""Methods Kit 050: count splitting for valid inference after clustering.

If Poisson counts X are thinned into X_train ~ Binomial(X, eps) and X_test = X - X_train,
then X_train and X_test are independent. Cluster on the training copy, test genes on the
test copy: the labels no longer depend on the data being tested, so p-values stay valid
(Neufeld, Gao, Popp, Battle & Witten, Biostatistics 2024; preprint 2022). For overdispersed
negative binomial counts the thinning must be a beta-binomial instead (negative binomial
count splitting, Neufeld et al. 2023 preprint; data thinning, Neufeld, Dharamshi, Gao &
Witten, JMLR 2024). `eps` is the fraction of counts given to the clustering copy.
This item implements both splits and checks independence, the false-positive rate of
cluster-then-test, and the power left over.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def sqdist(A, B):
    """Squared Euclidean distances between the rows of A and the rows of B."""
    d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    return np.maximum(d, 0.0)

def kmeans(X, k, rng, n_init=5, n_iter=100):
    """Lloyd's algorithm with k-means++ seeding. Returns (labels, centres, inertia)."""
    best = None
    for _ in range(n_init):
        C = [X[rng.integers(len(X))]]
        for _ in range(1, k):
            d2 = sqdist(X, np.array(C)).min(1)
            if d2.sum() <= 0:
                C.append(X[rng.integers(len(X))])
            else:
                C.append(X[rng.choice(len(X), p=d2 / d2.sum())])
        C = np.array(C, float)
        for _ in range(n_iter):
            lab = sqdist(X, C).argmin(1)
            newC = np.array([X[lab == j].mean(0) if np.any(lab == j) else C[j] for j in range(k)])
            if np.allclose(newC, C):
                break
            C = newC
        d = sqdist(X, C)
        lab = d.argmin(1)
        inertia = float(d[np.arange(len(X)), lab].sum())
        if best is None or inertia < best[2]:
            best = (lab, C, inertia)
    return best


def split_counts(C, eps, rng, size=None):
    """Split integer counts into (train, test). size=None: Poisson thinning, train ~ Bin(C, eps).
    size=b (NB size / inverse dispersion, scalar or per gene): train | C ~ BetaBinomial(C, eps*b, (1-eps)*b),
    which makes train ~ NB(eps*mu, eps*b) and test ~ NB((1-eps)*mu, (1-eps)*b) independent."""
    if size is None:
        p = np.full(C.shape, eps)
    else:
        b = np.broadcast_to(np.asarray(size, float), C.shape)
        p = rng.beta(eps * b, (1 - eps) * b)
    train = rng.binomial(C, p)
    return train, C - train


def simulate_nb(rng, n, mu, size=None):
    """Counts with per-gene means mu (n x G broadcast). size=None gives Poisson."""
    mu = np.broadcast_to(mu, (n, len(mu))) if np.ndim(mu) == 1 else mu
    if size is None:
        return rng.poisson(mu)
    lam = rng.gamma(size, mu / size)
    return rng.poisson(lam)


def welch_p(X, lab):
    a, b = X[lab == 0], X[lab == 1]
    z = (a.mean(0) - b.mean(0)) / np.sqrt(a.var(0, ddof=1) / len(a) + b.var(0, ddof=1) / len(b) + 1e-300)
    return np.array([math.erfc(abs(v) / math.sqrt(2)) for v in z])


def cluster2(C, rng):
    return kmeans(np.log1p(C), 2, rng, n_init=3)[0]


def null_rate(kind, reps=10, n=300, G=200, seed=0, size=None, eps=0.5, alpha=0.05):
    """False-positive rate of 'cluster into 2, test every gene' on one homogeneous population.
    kind: 'naive' (cluster and test the same counts), 'poisson_split', 'nb_split'."""
    rates = []
    for r in range(reps):
        rng = np.random.default_rng(seed * 100 + r)
        mu = rng.lognormal(0.5, 0.6, G)
        C = simulate_nb(rng, n, mu, size)
        if kind == "naive":
            lab = cluster2(C, rng)
            p = welch_p(np.log1p(C), lab)
        else:
            train, test = split_counts(C, eps, rng, size if kind == "nb_split" else None)
            lab = cluster2(train, rng)
            p = welch_p(np.log1p(test), lab)
        rates.append(np.mean(p < alpha))
    return float(np.mean(rates))


def train_test_correlation(C, eps, rng, size=None):
    """Mean over genes of the cell-wise correlation between train and test counts."""
    tr, te = split_counts(C, eps, rng, size)
    ok = (tr.std(0) > 0) & (te.std(0) > 0)
    return float(np.mean([np.corrcoef(tr[:, g], te[:, g])[0, 1] for g in np.nonzero(ok)[0]]))


def power_demo(eps, seed=0, n=300, G=200, n_de=30):
    """Two real groups; fraction of the n_de truly different genes found at Bonferroni 0.05."""
    rng = np.random.default_rng(seed)
    mu = rng.lognormal(0.5, 0.6, G)
    grp = np.repeat([0, 1], n // 2)
    MU = np.tile(mu, (n, 1))
    MU[np.ix_(grp == 1, np.arange(n_de))] *= 2.5
    C = rng.poisson(MU)
    if eps is None:
        lab = cluster2(C, rng)
        p = welch_p(np.log1p(C), lab)
    else:
        tr, te = split_counts(C, eps, rng)
        lab = cluster2(tr, rng)
        p = welch_p(np.log1p(te), lab)
    return float(np.mean(p[:n_de] < 0.05 / G)), float(np.mean(p[n_de:] < 0.05))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    mu = rng.lognormal(0.5, 0.6, 100)
    pois = simulate_nb(rng, 2000, mu)
    nb = simulate_nb(rng, 2000, mu, 3.0)
    corr = {"poisson_data_poisson_split": _r(train_test_correlation(pois, 0.5, rng), 3),
            "nb_data_poisson_split": _r(train_test_correlation(nb, 0.5, rng), 3),
            "nb_data_nb_split": _r(train_test_correlation(nb, 0.5, rng, 3.0), 3)}
    fp = {"poisson_data": {"naive": _r(null_rate("naive", seed=seed), 3),
                           "poisson_split": _r(null_rate("poisson_split", seed=seed), 3)},
          "nb_data_size3": {"naive": _r(null_rate("naive", seed=seed, size=3.0), 3),
                            "poisson_split": _r(null_rate("poisson_split", seed=seed, size=3.0), 3),
                            "nb_split": _r(null_rate("nb_split", seed=seed, size=3.0), 3)}}
    power = {}
    for e in (0.2, 0.5, 0.8):
        hit, fa = power_demo(e, seed=seed)
        power["eps_%.1f" % e] = {"true_DE_genes_found": _r(hit, 3), "null_genes_p_below_0.05": _r(fa, 3)}
    return {"item": "050-count-splitting", "seed": seed,
            "train_test_correlation_mean_over_genes": corr,
            "false_positive_rate_one_homogeneous_population": fp,
            "two_real_groups_split_power": power}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
