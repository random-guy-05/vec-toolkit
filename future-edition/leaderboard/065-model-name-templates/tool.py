#!/usr/bin/env python3
"""Toolkit 065: model-name templates and version counters that run across accounts.

Model names carry habits. This item
  1. normalises each name to a template (lower case, separators -> '-', digit runs -> '#');
  2. clusters templates by normalised Levenshtein distance (single link, union-find);
  3. for templates used by several accounts, merges their rows in time order and asks
     whether one version counter runs *across* the accounts (v3 on A, v4 on B, v5 on C ...)
     instead of each account counting from 1. Generic templates such as 'unet-v#' are
     shared by unrelated teams but restart per account, so they do not trigger.
All names are synthetic.
"""
import argparse
import json
import re
from collections import defaultdict

import numpy as np

ARCH = ("unet", "gnn", "vae", "ot", "knn", "mlp")
WORDS = ("Aster", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel",
         "Iris", "Juniper", "Kelp", "Larch", "Maple", "Nettle", "Olive", "Poppy")


def make_rows(seed, n_teams=16):
    """[(account, time, model_name)]; accounts K1..K3 share one global counter."""
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n_teams):
        acct, k = WORDS[i], int(rng.integers(3, 9))
        times = np.sort(rng.uniform(0, 1000, k))
        style = i % 3
        if style == 0:
            arch = ARCH[int(rng.integers(0, len(ARCH)))]
            names = ["%s-v%d" % (arch, j + 1) for j in range(k)]
        elif style == 1:
            stem = "%s_%s" % (acct.lower(), ARCH[int(rng.integers(0, len(ARCH)))])
            names = ["%s_%d" % (stem, j + 1) for j in range(k)]
        else:
            pool = ["baseline", "ensemble final", "try again", "best so far", "fixed genes",
                    "copy last stage", "mix 50 50", "sharper"]
            names = list(rng.choice(pool, k))
        rows += [(acct, float(t), n) for t, n in zip(times, names)]
    times = np.sort(rng.uniform(0, 1000, 12))
    accts = ["K1", "K2", "K3"]
    owner = list(rng.permutation(np.repeat(accts, 4)))
    start = int(rng.integers(2, 6))
    for j, (t, a) in enumerate(zip(times, owner)):
        sep = "-" if a != "K2" else "_"
        rows.append((a, float(t), "Kestrel%srun%s%d" % (sep, sep, start + j)))
    return sorted(rows, key=lambda r: r[1])


def template(name):
    s = re.sub(r"[\s_\-.]+", "-", name.strip().lower())
    return re.sub(r"\d+", "#", s)


def counter(name):
    m = re.findall(r"\d+", name)
    return int(m[-1]) if m else None


def levenshtein(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def cluster_templates(temps, max_dist=0.15):
    """Single-link clusters of templates with levenshtein / max(len) <= max_dist."""
    temps = sorted(set(temps))
    parent = list(range(len(temps)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(len(temps)):
        for j in range(i + 1, len(temps)):
            if levenshtein(temps[i], temps[j]) / max(len(temps[i]), len(temps[j])) <= max_dist:
                parent[find(i)] = find(j)
    groups = defaultdict(list)
    for i, t in enumerate(temps):
        groups[find(i)].append(t)
    return list(groups.values())


def counter_interleave(rows):
    """rows: [(account, time, name)] of one template cluster, counters only.
    step1_frac: share of consecutive (time-ordered) rows whose counter rises by exactly 1.
    switch_frac: share of consecutive rows where the account changes.
    dup_frac: share of counter values used by more than one account (restart-per-account)."""
    rows = sorted([r for r in rows if counter(r[2]) is not None], key=lambda r: r[1])
    accts = {r[0] for r in rows}
    if len(rows) < 2:
        return {"step1_frac": 0.0, "switch_frac": 0.0, "dup_frac": 0.0, "n_counted": len(rows)}
    step1 = [counter(b[2]) - counter(a[2]) == 1 for a, b in zip(rows, rows[1:])]
    switch = [a[0] != b[0] for a, b in zip(rows, rows[1:])]
    owners = defaultdict(set)
    for a, _, n in rows:
        owners[counter(n)].add(a)
    return {"step1_frac": round(float(np.mean(step1)), 3),
            "switch_frac": round(float(np.mean(switch)), 3),
            "dup_frac": round(float(np.mean([len(o) > 1 for o in owners.values()])), 3),
            "n_counted": len(rows), "n_counted_accounts": len(accts)}


def analyse(rows, max_dist=0.15, min_step1=0.8, min_rows=4):
    """Template clusters used by >= 2 accounts. shared_counter = one +1 counter runs through
    >= min_rows rows of >= 2 accounts with no counter value reused by another account."""
    temps = [template(r[2]) for r in rows]
    out, counterless = [], 0
    for cl in cluster_templates(temps, max_dist):
        members = [r for r, t in zip(rows, temps) if t in cl]
        accts = sorted({r[0] for r in members})
        if len(accts) < 2:
            continue
        s = counter_interleave(members)
        if s["n_counted"] == 0:
            counterless += 1
            continue
        s.update({"templates": sorted(cl), "accounts": accts, "n_rows": len(members),
                  "shared_counter": bool(s["step1_frac"] >= min_step1 and s["dup_frac"] == 0.0
                                         and s["switch_frac"] > 0 and s["n_counted"] >= min_rows
                                         and s.get("n_counted_accounts", 0) >= 2)})
        out.append(s)
    return sorted(out, key=lambda d: -d["step1_frac"]), counterless


def run(seed=7):
    rows = make_rows(seed)
    groups, counterless = analyse(rows)
    return {"seed": seed, "n_rows": len(rows), "n_accounts": len({r[0] for r in rows}),
            "n_templates": len({template(r[2]) for r in rows}),
            "example_names": [r[2] for r in rows[:6]],
            "multi_account_template_groups": groups,
            "shared_names_without_counter": counterless,
            "shared_counter_groups": [g["accounts"] for g in groups if g["shared_counter"]]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
