#!/usr/bin/env python3
"""Methods Kit 120: denoising score matching on a toy density.

The score of a density is the gradient of its log, s(x) = grad log p(x). Knowing the score is
enough to sample with Langevin dynamics, x <- x + (a/2) s(x) + sqrt(a) z. Denoising score
matching learns the score of the data blurred with Gaussian noise of scale sigma without ever
evaluating a density: corrupt a data point, x~ = x + sigma eps, and regress the network on the
direction back to the clean point,

    loss(sigma) = E || s_theta(x~, sigma) + eps / sigma ||^2 ,

whose minimiser is the score of the noised density p_sigma. Training one network for a ladder of
noise levels and sampling by annealed Langevin dynamics (large sigma first) gives a noise-
conditional score model. This item does that with a small MLP and hand-written backprop on a 2D
Gaussian mixture, where the true noised score is known exactly and the learned one can be checked.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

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


# ---------------------------------------------------------------- toy density with a known score
MEANS = np.array([[-2.0, -1.0], [2.0, -1.0], [0.0, 2.0]])
WEIGHTS = np.array([0.6, 0.3, 0.1])
SDS = np.array([0.4, 0.3, 0.5])


def mixture_sample(rng, n, means=MEANS, weights=WEIGHTS, sds=SDS):
    k = rng.choice(len(weights), size=n, p=weights)
    return means[k] + sds[k][:, None] * rng.normal(size=(n, means.shape[1]))


def mixture_score(x, sigma, means=MEANS, weights=WEIGHTS, sds=SDS):
    """Exact grad log p_sigma(x) for an isotropic Gaussian mixture blurred by N(0, sigma^2 I)."""
    var = sds ** 2 + sigma ** 2                                    # (K,)
    d = x[:, None, :] - means[None]                                # (n, K, D)
    logw = np.log(weights) - 0.5 * x.shape[1] * np.log(var) - 0.5 * (d ** 2).sum(2) / var
    r = np.exp(logw - logw.max(1, keepdims=True))
    r /= r.sum(1, keepdims=True)                                   # responsibilities
    return -(r[:, :, None] * d / var[None, :, None]).sum(1)


def nearest_mode_fractions(x, means=MEANS):
    k = np.argmin(((x[:, None, :] - means[None]) ** 2).sum(2), 1)
    return np.bincount(k, minlength=len(means)) / len(x)


# ---------------------------------------------------------------- score model
def noise_levels(sigma_max=3.0, sigma_min=0.05, L=10):
    """Geometric ladder of noise scales, largest first."""
    return np.geomspace(sigma_max, sigma_min, L)


def score(params, x, sigma):
    """s_theta(x, sigma) = net([x, log sigma]) / sigma (the net outputs sigma times the score)."""
    sig = np.broadcast_to(np.asarray(sigma, float), (len(x),))
    out = mlp_forward(params, np.hstack([x, np.log(sig)[:, None]]))[0]
    return out / sig[:, None]


def dsm_loss_and_grads(params, x, sigma, eps):
    """sigma^2-weighted DSM loss, mean over rows of ||sigma s_theta(x + sigma eps, sigma) + eps||^2.

    With s_theta = net / sigma this is simply ||net(x~, log sigma) + eps||^2.
    """
    xt = x + sigma[:, None] * eps
    out, cache = mlp_forward(params, np.hstack([xt, np.log(sigma)[:, None]]))
    r = out + eps
    loss = float(np.mean(np.sum(r ** 2, 1)))
    grads, _ = mlp_backward(params, cache, 2.0 * r / len(x))
    return loss, grads


def train_dsm(x, rng, sigmas, steps=8000, batch=256, hidden=64, lr=3e-3):
    """Fit one noise-conditional score network over all noise levels. Returns (params, losses)."""
    params = mlp_init(rng, [x.shape[1] + 1, hidden, hidden, x.shape[1]])
    opt = Adam(params, lr=lr)
    losses = []
    for s in range(steps):
        opt.lr = lr * (0.1 ** (s / steps))
        xb = x[rng.integers(len(x), size=batch)]
        sig = sigmas[rng.integers(len(sigmas), size=batch)]
        loss, grads = dsm_loss_and_grads(params, xb, sig, rng.normal(size=xb.shape))
        opt.step(params, grads)
        losses.append(loss)
    return params, losses


def fit_linear_dsm(x, sigma, rng):
    """Least-squares DSM with a linear score model s(x) = A x + b at one noise level.

    For Gaussian data N(mu, S) the solution is the exact noised score -(S + sigma^2 I)^-1 (x - mu).
    Returns (A, b).
    """
    eps = rng.normal(size=x.shape)
    xt = x + sigma * eps
    X = np.hstack([xt, np.ones((len(x), 1))])
    coef = np.linalg.lstsq(X, -eps / sigma, rcond=None)[0]
    return coef[:-1].T, coef[-1]


def annealed_langevin(score_fn, x0, sigmas, rng, steps_per_level=50, step_ratio=0.2, denoise=True):
    """Annealed Langevin dynamics (largest sigma first).

    At level sigma the step is a = step_ratio * sigma^2 (constant relative to the noise variance):
    x <- x + (a / 2) score(x, sigma) + sqrt(a) z. With denoise=True a final Tweedie step
    x + sigma_min^2 score(x, sigma_min) removes the leftover smallest-level noise.
    """
    x = np.array(x0, float)
    for sig in sigmas:
        a = step_ratio * sig ** 2
        for _ in range(steps_per_level):
            x = x + 0.5 * a * score_fn(x, sig) + np.sqrt(a) * rng.normal(size=x.shape)
    if denoise:
        x = x + sigmas[-1] ** 2 * score_fn(x, sigmas[-1])
    return x


def relative_score_error(score_fn, x_clean, sigma, rng):
    """E||s_theta - s*||^2 / E||s*||^2 on noised data points at one noise level."""
    xt = x_clean + sigma * rng.normal(size=x_clean.shape)
    true = mixture_score(xt, sigma)
    return float(np.sum((score_fn(xt, sigma) - true) ** 2) / np.sum(true ** 2))


# ---------------------------------------------------------------- evaluation
def energy_distance(a, b):
    """Energy distance 2E|A-B| - E|A-A'| - E|B-B'| (V-statistic), >= 0, 0 iff same distribution."""
    def md(p, q):
        return float(np.sqrt(((p[:, None, :] - q[None]) ** 2).sum(2)).mean())
    return 2 * md(a, b) - md(a, a) - md(b, b)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    sigmas = noise_levels()
    xtr, xte = mixture_sample(rng, 2000), mixture_sample(rng, 800)
    params, losses = train_dsm(xtr, rng, sigmas)
    learned = lambda x, s: score(params, x, s)
    errs = {"sigma_%g" % round(float(s), 3): round(relative_score_error(learned, xte, s, rng), 4)
            for s in sigmas[[0, 4, 7, 9]]}
    start = 3.0 * rng.normal(size=(800, 2))
    xs = annealed_langevin(learned, start, sigmas, rng)
    xs_exact = annealed_langevin(mixture_score, start, sigmas, rng)
    no_anneal = annealed_langevin(mixture_score, start, sigmas[-1:], rng, steps_per_level=500)
    gauss = rng.multivariate_normal(xtr.mean(0), np.cov(xtr.T), 800)
    return {"item": "120-denoising-score-matching", "seed": seed,
            "noise_levels": [round(float(s), 3) for s in sigmas],
            "dsm_loss_first100_last100": [round(float(np.mean(losses[:100])), 3), round(float(np.mean(losses[-100:])), 3)],
            "relative_score_error_vs_exact_noised_score": errs,
            "energy_distance_to_held_out": {
                "annealed_langevin_learned_score": round(energy_distance(xs, xte), 4),
                "annealed_langevin_exact_score": round(energy_distance(xs_exact, xte), 4),
                "single_gaussian": round(energy_distance(gauss, xte), 4),
                "fresh_real_cells_floor": round(energy_distance(mixture_sample(rng, 800), xte), 4)},
            "mode_fractions": {
                "true": WEIGHTS.tolist(),
                "annealed_learned_score": [round(float(f), 3) for f in nearest_mode_fractions(xs)],
                "langevin_smallest_sigma_only_exact_score": [round(float(f), 3) for f in nearest_mode_fractions(no_anneal)]}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
