"""Upload size changes plug-in scores, and head-truncation at a cell limit drops cell types.

Three scoring policies on the same synthetic generator at different upload sizes n:
(1) biased (V-statistic) MMD^2 on all uploaded cells, (2) unbiased MMD^2, (3) a fixed
evaluation size m drawn from every file. Plus the failure mode of silently keeping the
first L rows of an over-limit file.
"""
import argparse
import json

import numpy as np


def _sqd(a, b):
    return np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T, 0.0)


def mmd2(x, y, bw, unbiased=False):
    kxx = np.exp(-_sqd(x, x) / (2 * bw * bw))
    kyy = np.exp(-_sqd(y, y) / (2 * bw * bw))
    kxy = np.exp(-_sqd(x, y) / (2 * bw * bw))
    if unbiased:
        n, m = len(x), len(y)
        return float((kxx.sum() - n) / (n * (n - 1)) + (kyy.sum() - m) / (m * (m - 1)) - 2 * kxy.mean())
    return float(kxx.mean() + kyy.mean() - 2 * kxy.mean())


def sample_types(rng, n, props=(0.5, 0.3, 0.2), d=5, sort=False):
    centers = np.zeros((3, d)); centers[1, 0] = 3.0; centers[2, 1] = 3.0
    lab = rng.choice(3, n, p=list(props))
    if sort:
        lab = np.sort(lab)
    return centers[lab] + rng.normal(size=(n, d)), lab


def fixed_m_score(sub, truth, bw, m, rng):
    if len(sub) < m:
        raise ValueError("upload below evaluation size m: reject rather than pad")
    return mmd2(sub[rng.choice(len(sub), m, replace=False)], truth, bw)


def run_demo(seed, sizes=(250, 500, 1000, 2000), n_truth=600, m=250, reps=8, bw=1.0):
    rng = np.random.default_rng(seed)
    truth, _ = sample_types(rng, n_truth)
    table = {}
    for n in sizes:
        b, u, f = [], [], []
        for _ in range(reps):
            sub, _ = sample_types(rng, n)
            b.append(mmd2(sub, truth, bw)); u.append(mmd2(sub, truth, bw, unbiased=True))
            f.append(fixed_m_score(sub, truth, bw, m, rng))
        table[str(n)] = {"biased_all_rows": round(float(np.mean(b)), 6),
                         "unbiased_all_rows": round(float(np.mean(u)), 6),
                         "fixed_m_biased": round(float(np.mean(f)), 6)}
    # head truncation of a type-sorted file at a cell limit
    n_file, limit = 2000, 1200
    sub, lab = sample_types(rng, n_file, sort=True)
    head = lab[:limit]
    rnd = rng.choice(n_file, limit, replace=False)
    comp = lambda l: [round(float((l == k).mean()), 3) for k in range(3)]
    return {
        "bandwidth": round(bw, 4),
        "mean_score_by_upload_size": table,
        "truncation_demo": {
            "file_rows": n_file, "cell_limit": limit,
            "type_fractions_full_file": comp(lab),
            "type_fractions_head_truncated": comp(head),
            "type_fractions_random_subsample": comp(lab[rnd]),
            "mmd2_head_truncated": round(mmd2(sub[:limit], truth, bw), 6),
            "mmd2_random_subsample": round(mmd2(sub[rnd], truth, bw), 6)},
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
