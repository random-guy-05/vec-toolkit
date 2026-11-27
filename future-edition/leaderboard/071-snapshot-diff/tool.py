#!/usr/bin/env python3
"""Toolkit 071: diff two saved leaderboard snapshots.

If you save the public board as JSON now and then, a diff tells you what changed between
saves: new rows, rows that disappeared, rows whose scores changed in place (rescoring),
rows that were renamed (same team, time and scores, new model name), new teams, and how
every team's best rank moved. Rows are keyed by (team, track, model, scored_at); renames
are matched on (team, track, scored_at, metric tuple). Synthetic snapshots only.
"""
import argparse
import copy
import json

import numpy as np

METRICS = ("de", "dir", "mmd", "vario", "d2", "dice", "nbhd")
WORDS = ("Aster", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel",
         "Iris", "Juniper", "Kelp", "Larch", "Maple", "Nettle", "Olive", "Poppy")


def make_row(rng, team, t, lvl):
    v = np.round(lvl + rng.normal(0, 3, len(METRICS)), 4)
    return {"team": team, "track": "open", "model": "%s-m%d" % (team.lower(), int(t)),
            "scored_at": "2030-01-%02dT%02d:%02d:00Z" % (1 + int(t) // 24, int(t) % 24, int(rng.integers(0, 60))),
            "metrics": dict(zip(METRICS, v.tolist()))}


def make_snapshots(seed, n_teams=12):
    """Snapshot B = A + 6 new rows (one from a new team) - 1 removed row + 1 rescored row
    + 1 renamed row. Returns (A, B, truth)."""
    rng = np.random.default_rng(seed)
    lv = {WORDS[i]: rng.normal(65, 5) for i in range(n_teams + 1)}
    a = [make_row(rng, WORDS[i], t, lv[WORDS[i]]) for i in range(n_teams)
         for t in np.sort(rng.choice(200, 3, replace=False))]
    b = copy.deepcopy(a)
    new = [make_row(rng, WORDS[int(rng.integers(0, n_teams))], 200 + 5 * k, lv[WORDS[0]] + 3) for k in range(5)]
    new.append(make_row(rng, WORDS[n_teams], 230, lv[WORDS[n_teams]]))
    b += new
    i_rm, i_rs, i_rn = rng.choice(len(a), 3, replace=False)
    removed = b[i_rm]
    b[i_rs]["metrics"]["mmd"] = round(b[i_rs]["metrics"]["mmd"] - 1.5, 4)
    b[i_rn]["model"] = b[i_rn]["model"] + "-renamed"
    truth = {"added": len(new), "removed_key": key(removed), "rescored_key": key(a[i_rs]),
             "renamed_from": key(a[i_rn]), "new_team": WORDS[n_teams]}
    b = [r for k, r in enumerate(b) if k != i_rm]
    return a, b, truth


def key(r):
    return (r["team"], r["track"], r["model"], r["scored_at"])


def soft_key(r):
    return (r["team"], r["track"], r["scored_at"], tuple(r["metrics"][m] for m in sorted(r["metrics"])))


def best_ranks(rows):
    best = {}
    for r in rows:
        s = float(np.mean(list(r["metrics"].values())))
        best[r["team"]] = max(best.get(r["team"], -np.inf), s)
    order = sorted(best, key=lambda t: -best[t])
    return {t: i + 1 for i, t in enumerate(order)}, best


def diff(a, b):
    ka, kb = {key(r): r for r in a}, {key(r): r for r in b}
    only_a = [k for k in ka if k not in kb]
    only_b = [k for k in kb if k not in ka]
    sa = {soft_key(ka[k]): k for k in only_a}
    renamed = [(sa[soft_key(kb[k])], k) for k in only_b if soft_key(kb[k]) in sa]
    ren_a, ren_b = {x for x, _ in renamed}, {y for _, y in renamed}
    rescored = []
    for k in sorted(ka.keys() & kb.keys()):
        ch = {m: round(kb[k]["metrics"][m] - ka[k]["metrics"][m], 4)
              for m in ka[k]["metrics"] if ka[k]["metrics"][m] != kb[k]["metrics"].get(m)}
        if ch:
            rescored.append({"key": list(k), "changes": ch})
    ra, _ = best_ranks(a)
    rb, _ = best_ranks(b)
    moves = {t: ra[t] - rb[t] for t in rb if t in ra and ra[t] != rb[t]}
    return {"added": [list(k) for k in only_b if k not in ren_b],
            "removed": [list(k) for k in only_a if k not in ren_a],
            "renamed": [{"from": list(x), "to": list(y)} for x, y in renamed],
            "rescored": rescored,
            "new_teams": sorted(set(rb) - set(ra)), "gone_teams": sorted(set(ra) - set(rb)),
            "rank_moves_up_positive": dict(sorted(moves.items(), key=lambda kv: -kv[1]))}


def run(seed=7):
    a, b, truth = make_snapshots(seed)
    d = diff(a, b)
    d["n_added"] = len(d.pop("added"))
    return {"seed": seed, "rows_a": len(a), "rows_b": len(b), "diff": d,
            "planted": {"added": truth["added"], "removed": list(truth["removed_key"]),
                        "rescored": list(truth["rescored_key"]), "renamed_from": list(truth["renamed_from"]),
                        "new_team": truth["new_team"]}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--a", help="optional snapshot JSON (list of rows) to diff instead of the demo")
    ap.add_argument("--b", help="second snapshot JSON")
    args = ap.parse_args()
    if args.a and args.b:
        with open(args.a) as fa, open(args.b) as fb:
            print(json.dumps(diff(json.load(fa), json.load(fb)), indent=2, allow_nan=False))
    else:
        print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
