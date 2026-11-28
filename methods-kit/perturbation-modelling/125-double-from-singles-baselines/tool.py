#!/usr/bin/env python3
"""Methods Kit 125: predicting double perturbations from singles, additive and graph-prior baselines.

Given the measured effect of every single perturbation and of some pairs, how
well can we predict the pairs that were not measured? Two baselines are worth
beating before anything more complex is tried:

* additive: d_AB = d_A + d_B (no interaction);
* graph prior: additive plus a predicted interaction, taken as a weighted mean
  of the interactions measured for pairs (A', B') whose members are close to A
  and B in a prior gene-gene graph (shared pathway, complex, co-expression).

The graph prior only helps when interactions really are smooth over the graph,
and this item shows both outcomes.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def additive_prediction(S, pairs):
    """S: (n_perts, genes) single effects; pairs: list of (a, b)."""
    return np.array([S[a] + S[b] for a, b in pairs])


def graph_prior_prediction(S, W, known_pairs, known_double, target_pairs, shrink=1.0):
    """Additive prediction plus a graph-smoothed interaction.

    W: (n_perts, n_perts) non-negative similarity in the prior graph, W[a, a] = 1.
    known_double: (len(known_pairs), genes) measured double effects.
    The interaction of a target pair (a, b) is
        sum_k w_k delta_k / (sum_k w_k + shrink),
    with w_k = max(W[a, u_k] W[b, v_k], W[a, v_k] W[b, u_k]) over known pairs (u_k, v_k).
    """
    ku = np.array([p[0] for p in known_pairs])
    kv = np.array([p[1] for p in known_pairs])
    delta = known_double - additive_prediction(S, known_pairs)
    out = []
    for a, b in target_pairs:
        w = np.maximum(W[a, ku] * W[b, kv], W[a, kv] * W[b, ku])
        out.append(S[a] + S[b] + (w @ delta) / (w.sum() + shrink))
    return np.array(out)


def mse(pred, truth):
    return float(((pred - truth) ** 2).mean())


def simulate(rng, interaction="smooth", n_perts=12, n_modules=3, P=30, noise=0.1, int_scale=1.0):
    """Perturbations come in modules. Singles are noisy; the interaction of a pair
    depends only on the pair of modules ('smooth') or is drawn independently for every pair ('random')."""
    module = np.arange(n_perts) % n_modules
    S_true = rng.normal(0, 1, (n_perts, P)) * (rng.random((n_perts, P)) < 0.4)
    K = rng.normal(0, int_scale, (n_modules, n_modules, P))
    K = (K + K.transpose(1, 0, 2)) / 2
    pairs = [(a, b) for a in range(n_perts) for b in range(a + 1, n_perts)]
    D_true, add = [], []
    for a, b in pairs:
        delta = K[module[a], module[b]] if interaction == "smooth" else rng.normal(0, int_scale / 2, P)
        D_true.append(S_true[a] + S_true[b] + delta)
    D_true = np.array(D_true)
    S_obs = S_true + rng.normal(0, noise, S_true.shape)
    D_obs = D_true + rng.normal(0, noise, D_true.shape)
    return S_obs, pairs, D_true, D_obs, module


def evaluate(rng, interaction, prior="correct", frac_test=0.3, shrink=1.0):
    S, pairs, D_true, D_obs, module = simulate(rng, interaction)
    n = len(pairs)
    test = rng.random(n) < frac_test
    tr, te = np.nonzero(~test)[0], np.nonzero(test)[0]
    if prior == "correct":
        lab = module
    else:
        lab = rng.permutation(module)       # a graph that does not match the biology
    W = (lab[:, None] == lab[None, :]).astype(float)
    tp = [pairs[i] for i in te]
    kp = [pairs[i] for i in tr]
    pa = additive_prediction(S, tp)
    pg = graph_prior_prediction(S, W, kp, D_obs[tr], tp, shrink)
    truth = D_true[te]
    return {"additive": mse(pa, truth), "graph_prior": mse(pg, truth),
            "control_only": mse(np.zeros_like(truth), truth)}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {}
    for name, inter, prior in [("smooth interactions, correct prior graph", "smooth", "correct"),
                               ("smooth interactions, wrong prior graph", "smooth", "wrong"),
                               ("pair-specific random interactions, correct prior graph", "random", "correct")]:
        acc = {"additive": [], "graph_prior": [], "control_only": []}
        for _ in range(20):
            e = evaluate(rng, inter, prior)
            for k in acc:
                acc[k].append(e[k])
        m = {k: float(np.mean(v)) for k, v in acc.items()}
        out[name] = {"mse_additive": _r(m["additive"]), "mse_graph_prior": _r(m["graph_prior"]),
                     "mse_no_effect": _r(m["control_only"]),
                     "graph_over_additive": _r(m["graph_prior"] / m["additive"], 3)}
    return {"item": "125-double-from-singles-baselines", "seed": seed, "repeats_per_setting": 20,
            "held_out_pairs_mean_squared_error": out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
