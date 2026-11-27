"""Gene-panel mismatch policy: which rule for missing genes removes the incentive to omit?

Per-gene skill s_g = 50 + 50 (f_g - e_g)/(f_g - c_g) (floor f_g, ceiling c_g, error e_g),
averaged over the official panel. A participant can drop genes they expect to do badly
on. Policies for a missing gene: average over present genes only ("drop"), score the
gene as an all-zero prediction ("zero_fill"), or give it the floor skill 50 ("floor_fill").
Also shows what happens when columns are matched by position instead of by name.
"""
import argparse
import json

import numpy as np


def per_gene_error(pred, truth):
    return ((pred - truth) ** 2).mean(0)


def panel_score(pred, names, truth, truth_names, floor_err, ceil_err, policy, match="name"):
    G = len(truth_names)
    if match == "name":
        pos = {n: i for i, n in enumerate(names)}
        cols = [pos.get(n) for n in truth_names]
    else:  # position
        cols = [i if i < pred.shape[1] else None for i in range(G)]
    skills = []
    for g, c in enumerate(cols):
        if c is None:
            if policy == "drop":
                continue
            if policy == "floor_fill":
                skills.append(50.0); continue
            e = float((truth[:, g] ** 2).mean())             # zero_fill
        else:
            e = float(((pred[:, c] - truth[:, g]) ** 2).mean())
        skills.append(50.0 + 50.0 * (floor_err[g] - e) / (floor_err[g] - ceil_err[g]))
    return float(np.mean(skills))


def make_world(rng, n=300, G=60):
    names = [f"g{i:03d}" for i in range(G)]
    mean = rng.uniform(0.5, 8.0, G)
    truth = mean + rng.normal(size=(n, G))
    floor_bias = rng.uniform(1.5, 2.0, G) * rng.choice([-1, 1], G)
    floor_pred = mean + floor_bias + rng.normal(size=(n, G))   # floor baseline: biased per gene
    difficulty = rng.uniform(0.0, 2.2, G)                    # hard genes get large bias
    pred = mean + difficulty * rng.choice([-1, 1], G) + rng.normal(size=(n, G))
    rep = mean + rng.normal(size=(n, G))                     # independent replicate -> ceiling
    return names, truth, pred, per_gene_error(floor_pred, truth), per_gene_error(rep, truth)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    names, truth, pred, f, c = make_world(rng)
    own = per_gene_error(pred, truth + rng.normal(0, 0.3, truth.shape))   # participant's noisy local view
    own_skill = 50 + 50 * (f - own) / (f - c)
    out = {"policies": {}}
    strategies = {
        "full_panel": np.arange(len(names)),
        "drop_below_own_median": np.flatnonzero(own_skill >= np.median(own_skill)),
        "drop_below_own_floor": np.flatnonzero(own_skill >= 50),
    }
    for pol in ("drop", "zero_fill", "floor_fill"):
        row = {}
        for sname, keep in strategies.items():
            row[sname] = round(panel_score(pred[:, keep], [names[i] for i in keep], truth, names, f, c, pol), 3)
        row["gain_from_median_pruning"] = round(row["drop_below_own_median"] - row["full_panel"], 3)
        out["policies"][pol] = row
    perm = rng.permutation(len(names))
    out["column_matching_on_shuffled_file"] = {
        "by_name": round(panel_score(pred[:, perm], [names[i] for i in perm], truth, names, f, c, "floor_fill"), 3),
        "by_position": round(panel_score(pred[:, perm], [names[i] for i in perm], truth, names, f, c,
                                         "floor_fill", match="position"), 3)}
    out["genes_dropped"] = {k: int(len(names) - len(v)) for k, v in strategies.items()}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
