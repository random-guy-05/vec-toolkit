"""Toolkit 159: nested cross-validation. The CV score of the configuration you picked is optimistic.

If you try many configurations (features, regularisation, hyperparameters)
and report the cross-validated error of the winner, that number is biased
low: the winner was chosen partly because its folds happened to be easy.
Nested CV puts the whole selection procedure inside an outer loop, so the
outer error estimates the error of "select, then refit". Here a ridge
regression picks among random feature subsets and penalties.
"""
import argparse
import json

import numpy as np


def kfold_indices(n, k, rng):
    """List of (train_idx, test_idx) for a shuffled k-fold partition."""
    perm = rng.permutation(n)
    folds = np.array_split(perm, k)
    return [(np.concatenate([folds[j] for j in range(k) if j != i]), folds[i]) for i in range(k)]


def ridge_fit(X, y, lam):
    """Ridge with an unpenalised intercept. Returns (intercept, coef)."""
    xm, ym = X.mean(0), y.mean()
    Xc = X - xm
    coef = np.linalg.solve(Xc.T @ Xc + lam * np.eye(X.shape[1]), Xc.T @ (y - ym))
    return ym - xm @ coef, coef


def mse(X, y, model):
    b0, b = model
    return float(np.mean((y - b0 - X @ b) ** 2))


def cv_error(X, y, config, folds):
    feats, lam = config
    return float(np.mean([mse(X[te][:, feats], y[te], ridge_fit(X[tr][:, feats], y[tr], lam))
                          for tr, te in folds]))


def select(X, y, configs, folds):
    errs = [cv_error(X, y, c, folds) for c in configs]
    i = int(np.argmin(errs))
    return configs[i], errs[i]


def nested_cv_error(X, y, configs, rng, outer=5, inner=5):
    """Outer-loop error of the full 'select by inner CV, refit, predict' procedure."""
    errs = []
    for tr, te in kfold_indices(len(y), outer, rng):
        cfg, _ = select(X[tr], y[tr], configs, kfold_indices(len(tr), inner, rng))
        errs.append(mse(X[te][:, cfg[0]], y[te], ridge_fit(X[tr][:, cfg[0]], y[tr], cfg[1])))
    return float(np.mean(errs))


def make_problem(rng, n=60, p=30, signal=(0.3, 0.2), noise=1.0):
    coef = np.zeros(p)
    coef[: len(signal)] = signal
    gen = lambda m: (lambda X: (X, X @ coef + rng.normal(0, noise, m)))(rng.normal(size=(m, p)))
    return gen(n), gen(5000)


def make_configs(rng, p=30, n_subsets=60, size=5, lams=(0.1, 3.0, 30.0)):
    subsets = [np.sort(rng.choice(p, size, replace=False)) for _ in range(n_subsets)]
    return [(s, l) for s in subsets for l in lams]


def one_replicate(rng):
    (X, y), (Xt, yt) = make_problem(rng)
    configs = make_configs(rng)
    cfg, cv_sel = select(X, y, configs, kfold_indices(len(y), 5, rng))
    true_err = mse(Xt[:, cfg[0]], yt, ridge_fit(X[:, cfg[0]], y, cfg[1]))
    return {"selected_cv": cv_sel, "nested_cv": nested_cv_error(X, y, configs, rng),
            "true_test": true_err}


def demo(seed=7, reps=20):
    rng = np.random.default_rng(seed)
    res = [one_replicate(rng) for _ in range(reps)]
    avg = {k: float(np.mean([r[k] for r in res])) for k in ("selected_cv", "nested_cv", "true_test")}
    r = lambda v: round(float(v), 4)
    return {
        "setting": {"n": 60, "features": 30, "true_signal_coefs": [0.3, 0.2],
                    "configs": "60 random 5-feature subsets x 3 ridge penalties",
                    "outer_folds": 5, "inner_folds": 5, "replicates": reps},
        "reference_mse": {"irreducible_noise": 1.0, "predict_the_mean": r(1.0 + 0.3 ** 2 + 0.2 ** 2)},
        "mean_mse": {k: r(v) for k, v in avg.items()},
        "optimism_selected_cv": r(avg["true_test"] - avg["selected_cv"]),
        "bias_nested_cv": r(avg["nested_cv"] - avg["true_test"]),
        "fraction_reps_selected_cv_below_true": r(np.mean([x["selected_cv"] < x["true_test"] for x in res])),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
