#!/usr/bin/env python3
"""Methods Kit 107: a tiny variational autoencoder with a negative-binomial decoder.

A VAE turns an autoencoder into a generative model: the code z gets a standard normal prior,
the encoder outputs a Gaussian q(z | x), and training maximises the evidence lower bound

    ELBO = E_q[log p(x | z)] - KL(q(z | x) || N(0, I)).

For counts, p(x | z) is a negative binomial whose mean is s_i * exp(f(z)) (s_i is the size
factor) and whose size theta_g is a learned per-gene parameter. This item implements the
whole thing with hand-written backprop: the reparameterisation trick, the NB log-likelihood
gradients (with digamma) and the closed-form Gaussian KL.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np

def mlp_init(rng, sizes, out_scale=1.0):
    """Flat parameter list [W0, b0, W1, b1, ...] for a tanh MLP with a linear output layer."""
    params = []
    for i in range(len(sizes) - 1):
        params.append(rng.normal(0.0, np.sqrt(1.0 / sizes[i]), (sizes[i], sizes[i + 1])))
        params.append(np.zeros(sizes[i + 1]))
    params[-2] = params[-2] * out_scale
    return params


def mlp_forward(params, x):
    """Return (output, cache). cache[l] is the input of layer l; cache[-1] is the output."""
    h = x
    cache = [x]
    n = len(params) // 2
    for l in range(n):
        z = h @ params[2 * l] + params[2 * l + 1]
        h = np.tanh(z) if l < n - 1 else z
        cache.append(h)
    return h, cache


def mlp_backward(params, cache, gout):
    """Backprop gout = dLoss/d(output). Returns (grads, grad_wrt_input)."""
    n = len(params) // 2
    grads = [None] * len(params)
    g = gout
    for l in range(n - 1, -1, -1):
        if l < n - 1:
            g = g * (1.0 - cache[l + 1] ** 2)
        grads[2 * l] = cache[l].T @ g
        grads[2 * l + 1] = g.sum(0)
        g = g @ params[2 * l].T
    return grads, g


class Adam:
    """Adam optimiser acting in place on a list of arrays."""

    def __init__(self, params, lr=1e-2, b1=0.9, b2=0.999, eps=1e-8):
        self.lr, self.b1, self.b2, self.eps, self.t = lr, b1, b2, eps, 0
        self.m = [np.zeros_like(p) for p in params]
        self.v = [np.zeros_like(p) for p in params]

    def step(self, params, grads):
        self.t += 1
        for i, (p, g) in enumerate(zip(params, grads)):
            self.m[i] = self.b1 * self.m[i] + (1 - self.b1) * g
            self.v[i] = self.b2 * self.v[i] + (1 - self.b2) * g * g
            mh = self.m[i] / (1 - self.b1 ** self.t)
            vh = self.v[i] / (1 - self.b2 ** self.t)
            p -= self.lr * mh / (np.sqrt(vh) + self.eps)

_lgamma = np.vectorize(math.lgamma, otypes=[float])


def digamma(x):
    """psi(x) for x > 0: recurrence up to x >= 6, then the asymptotic series."""
    x = np.array(x, float)
    shape = x.shape
    x = np.atleast_1d(x).ravel().copy()
    r = np.zeros_like(x)
    while True:
        m = x < 6.0
        if not m.any():
            break
        r[m] -= 1.0 / x[m]
        x[m] += 1.0
    f = 1.0 / (x * x)
    out = r + np.log(x) - 0.5 / x - f * (1 / 12 - f * (1 / 120 - f * (1 / 252 - f * (1 / 240 - f / 132))))
    return out.reshape(shape)


def trigamma(x):
    """psi'(x) for x > 0."""
    x = np.array(x, float)
    shape = x.shape
    x = np.atleast_1d(x).ravel().copy()
    r = np.zeros_like(x)
    while True:
        m = x < 6.0
        if not m.any():
            break
        r[m] += 1.0 / (x[m] ** 2)
        x[m] += 1.0
    inv = 1.0 / x
    f = inv * inv
    out = r + inv + 0.5 * f + inv * f * (1 / 6 - f * (1 / 30 - f * (1 / 42 - f / 30)))
    return out.reshape(shape)


def nb_logpmf(x, mu, theta):
    """log NB(x | mean mu, size theta); variance mu + mu^2 / theta."""
    x = np.asarray(x, float)
    return (_lgamma(x + theta) - _lgamma(theta) - _lgamma(x + 1.0)
            + theta * (np.log(theta) - np.log(theta + mu)) + x * (np.log(mu) - np.log(theta + mu)))


def nb_theta_score(x, mu, theta, w=None):
    """First and second derivative of the (weighted) NB log-likelihood in theta."""
    w = np.ones_like(x, float) if w is None else w
    g = np.sum(w * (digamma(x + theta) - digamma(theta) + np.log(theta) + 1.0 - np.log(theta + mu)
                    - (x + theta) / (theta + mu)))
    h = np.sum(w * (trigamma(x + theta) - trigamma(theta) + 1.0 / theta - 1.0 / (theta + mu)
                    - (mu - x) / (theta + mu) ** 2))
    return g, h


def nb_moments_start(x, s, w=None):
    """Moments start: m = sum x / sum s, theta from var = mu + mu^2 / theta."""
    w = np.ones_like(x, float) if w is None else w
    m = np.sum(w * x) / np.sum(w * s)
    mu = s * m
    phi = np.sum(w * ((x - mu) ** 2 - mu)) / max(np.sum(w * mu ** 2), 1e-12)
    theta = 1.0 / phi if phi > 1e-4 else 1e4
    return max(m, 1e-8), float(np.clip(theta, 1e-2, 1e6))


def nb_fit(x, s=None, w=None, start=None, iters=40, tol=1e-9):
    """Maximum-likelihood NB for one gene: mu_i = s_i * m, size theta.

    Alternates a Newton step for log m (concave for fixed theta) with a damped Newton step for
    log theta. Starts at the moments estimate unless `start=(m, theta)` is given.
    """
    x = np.asarray(x, float)
    s = np.ones_like(x) if s is None else np.asarray(s, float)
    w = np.ones_like(x) if w is None else np.asarray(w, float)
    m, theta = start if start is not None else nb_moments_start(x, s, w)
    lo, hi = math.log(1e-3), math.log(1e6)
    ll = np.sum(w * nb_logpmf(x, s * m, theta))
    n_it = 0
    for n_it in range(1, iters + 1):
        old = ll
        for _ in range(3):
            mu = s * m
            g = np.sum(w * (x - mu) * theta / (theta + mu))
            h = np.sum(w * theta * mu * (theta + x) / (theta + mu) ** 2)
            m = m * math.exp(float(np.clip(g / max(h, 1e-12), -2, 2)))
        g, h = nb_theta_score(x, s * m, theta, w)
        gz, hz = theta * g, theta * g + theta ** 2 * h
        step = -gz / hz if hz < 0 else math.copysign(1.0, gz)
        step = float(np.clip(step, -2, 2))
        z0 = math.log(theta)
        ll0 = np.sum(w * nb_logpmf(x, s * m, theta))
        for _ in range(12):
            z = float(np.clip(z0 + step, lo, hi))
            ll_new = np.sum(w * nb_logpmf(x, s * m, math.exp(z)))
            if ll_new >= ll0 - 1e-12:
                break
            step *= 0.5
        else:
            z, ll_new = z0, ll0
        theta = math.exp(z)
        ll = ll_new
        if abs(ll - old) < tol * (1.0 + abs(ll)):
            break
    return {"m": float(m), "theta": float(theta), "loglik": float(ll), "n_iter": n_it}


def make_counts(rng, n=300, g=20, k=3):
    """k planted cell types with distinct gene programmes, NB noise, varying depth."""
    cl = rng.integers(0, k, n)
    prog = rng.normal(0.0, 1.0, (k, g))
    base = rng.normal(0.0, 0.4, g)
    size = np.exp(rng.normal(0.0, 0.3, n))
    mu = size[:, None] * np.exp(base + prog[cl])
    theta = 6.0
    return rng.poisson(rng.gamma(theta, mu / theta)).astype(float), cl, size


class NBVAE:
    def __init__(self, g, k, h, rng):
        self.k = k
        self.enc = mlp_init(rng, [g, h, 2 * k], out_scale=0.1)          # mean and log-variance of q(z|x)
        self.dec = mlp_init(rng, [k, h, g])
        self.log_theta = np.full(g, math.log(5.0))
        self.ne, self.nd = len(self.enc), len(self.dec)

    @property
    def params(self):
        return self.enc + self.dec + [self.log_theta]

    def _split(self, params):
        return params[:self.ne], params[self.ne:self.ne + self.nd], params[-1]

    def elbo_and_grads(self, x, size, eps, params=None, beta=1.0):
        """Negative ELBO per cell (a loss to minimise) and its gradients, for fixed noise eps.

        beta scales the KL term (1 is the true ELBO; a warm-up from 0 helps early training)."""
        params = self.params if params is None else params
        enc, dec, lt = self._split(params)
        n, k = len(x), self.k
        inp = np.log1p(x / size[:, None])
        out, ce = mlp_forward(enc, inp)
        m, lv = out[:, :k], np.clip(out[:, k:], -8.0, 4.0)
        std = np.exp(0.5 * lv)
        z = m + std * eps
        f, cd = mlp_forward(dec, z)
        f = np.clip(f, -12.0, 12.0)
        mu = size[:, None] * np.exp(f)
        th = np.exp(lt)[None, :]
        ll = nb_logpmf(x, mu, th)
        kl = 0.5 * np.sum(m ** 2 + np.exp(lv) - 1.0 - lv, 1)
        loss = float(np.mean(-ll.sum(1) + beta * kl))
        # gradients of the loss (per-cell mean)
        d_f = -th * (x - mu) / (th + mu) / n                                  # d(-ll)/d(log mu)
        d_lt = -(th * (digamma(x + th) - digamma(th) + np.log(th) + 1.0 - np.log(th + mu)
                       - (x + th) / (th + mu))).sum(0) / n
        gd, gz = mlp_backward(dec, cd, d_f)
        d_m = gz + beta * m / n
        d_lv = gz * eps * 0.5 * std + beta * 0.5 * (np.exp(lv) - 1.0) / n
        d_lv = d_lv * ((out[:, k:] > -8.0) & (out[:, k:] < 4.0))
        ge, _ = mlp_backward(enc, ce, np.hstack([d_m, d_lv]))
        return loss, ge + gd + [d_lt]

    def encode(self, x, size):
        out, _ = mlp_forward(self.enc, np.log1p(x / size[:, None]))
        return out[:, :self.k]

    def sample(self, n, rng, size=None):
        z = rng.normal(size=(n, self.k))
        size = np.ones(n) if size is None else size
        mu = size[:, None] * np.exp(np.clip(mlp_forward(self.dec, z)[0], -12, 12))
        th = np.exp(self.log_theta)[None, :]
        return rng.poisson(rng.gamma(th, mu / th)).astype(float)


def train(vae, x, size, rng, epochs=400, lr=0.005, kl_warmup=100):
    opt = Adam(vae.params, lr=lr)
    hist = []
    for e in range(epochs):
        eps = rng.normal(size=(len(x), vae.k))
        w = min(1.0, (e + 1) / kl_warmup)
        loss, grads = vae.elbo_and_grads(x, size, eps, beta=w)
        opt.step(vae.params, grads)
        hist.append(loss)
    return hist


def silhouette_like(z, labels):
    """Mean over cells of (nearest other-cluster centroid distance - own) / larger of the two."""
    cents = np.array([z[labels == c].mean(0) for c in np.unique(labels)])      # labels are 0..k-1
    d = np.linalg.norm(z[:, None, :] - cents[None], axis=2)
    own = d[np.arange(len(z)), labels]
    d2 = d.copy()
    d2[np.arange(len(z)), labels] = np.inf
    other = d2.min(1)
    return float(np.mean((other - own) / np.maximum(other, own)))


def run_demo(seed):
    rng = np.random.default_rng(seed)
    x, cl, size = make_counts(rng)
    vae = NBVAE(x.shape[1], 3, 24, rng)
    eps = rng.normal(size=(len(x), 3))
    loss0 = vae.elbo_and_grads(x, size, eps)[0]
    hist = train(vae, x, size, rng)
    loss1 = vae.elbo_and_grads(x, size, rng.normal(size=(len(x), 3)))[0]
    z = vae.encode(x, size)
    xs = vae.sample(len(x), rng, size=size)
    xs_n = np.log1p(xs / size[:, None])
    gene_mean_corr = float(np.corrcoef(xs_n.mean(0), np.log1p(x / size[:, None]).mean(0))[0, 1])
    gene_var_corr = float(np.corrcoef(xs_n.var(0), np.log1p(x / size[:, None]).var(0))[0, 1])
    return {"item": "107-vae-negative-binomial", "seed": seed, "cells": int(len(x)), "genes": int(x.shape[1]),
            "negative_elbo_per_cell": {"before_training": round(loss0, 2), "after_training": round(loss1, 2)},
            "learned_theta_median": round(float(np.median(np.exp(vae.log_theta))), 2), "planted_theta": 6.0,
            "latent_cluster_separation_score": round(silhouette_like(z, cl), 3),
            "prior_samples_vs_real": {"gene_mean_correlation": round(gene_mean_corr, 3),
                                      "gene_variance_correlation": round(gene_var_corr, 3)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
