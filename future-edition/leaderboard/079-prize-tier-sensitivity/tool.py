#!/usr/bin/env python3
"""Toolkit 079: how prize tiers move when flagged rows are removed.

Before an organiser acts on integrity flags, they should know which prize decisions
actually hinge on which flag. This tool takes a board (rows with team and score), a list
of flags (row, evidence bits) and a set of prize tiers, and reports:

* the tiers under two removal policies, `drop_rows` (remove flagged rows, the team keeps
  its best remaining row) and `drop_team` (any flag removes the whole team), swept over
  the evidence threshold T;
* the thresholds at which the podium changes (breakpoints);
* which single flags are decisive (removing that flag alone changes the podium);
* each tier boundary's score margin in units of the scorer's noise sd, and podium
  probabilities under that noise, so a tier change caused by a removal can be compared
  with a change that noise alone would cause.

Teams, rows and flags are synthetic and invented. A flag is evidence for review, not a
finding; the tool shows consequences of policies, it does not recommend removing anyone.
"""
import argparse
import json
import math

import numpy as np

NAMES = ("Agate", "Basalt", "Cobalt", "Dolomite", "Epidote", "Feldspar", "Garnet", "Halite",
         "Ilmenite", "Jasper", "Kyanite", "Lazurite", "Mica", "Nepheline", "Olivine", "Pyrite",
         "Quartz", "Rutile", "Spinel", "Talc", "Ulexite", "Vesuvianite", "Wollastonite",
         "Xenotime", "Yttrite", "Zircon", "Azurite", "Beryl", "Calcite", "Diopside")
TIERS = (("gold", 1, 1), ("silver", 2, 2), ("bronze", 3, 3), ("finalist", 4, 10))


def make_board(seed, n_teams=30):
    """Rows: (team, score). Flags: (row index, bits). Flagged rows are planted on strong teams;
    some flagged rows are not their team's best row, so removing them changes nothing."""
    rng = np.random.default_rng(seed)
    teams, scores = [], []
    skill = np.sort(rng.normal(65, 5, n_teams))[::-1]
    for i in range(n_teams):
        for _ in range(int(rng.integers(2, 9))):
            teams.append("team-" + NAMES[i].lower())
            scores.append(skill[i] + rng.normal(0, 1.5))
    teams, scores = np.array(teams), np.array(scores)
    order = [t for t in dict.fromkeys(teams)]
    flags = []
    plan = ((0, 3.0, 9.0), (1, 4.0, 52.0), (2, -2.0, 31.0), (3, 5.0, 18.0), (5, 6.0, 24.0), (8, 7.5, 12.0))
    for rank_pos, bump, bits in plan:
        rows = np.flatnonzero(teams == order[rank_pos])
        r = int(rows[rng.integers(len(rows))])
        scores[r] = scores[rows].max() + bump if bump > 0 else scores[rows].min() + bump
        flags.append((r, bits))
    return teams, np.round(scores, 2), flags


def team_best(teams, scores, keep):
    best = {}
    for t, s, k in zip(teams, scores, keep):
        if k and (t not in best or s > best[t]):
            best[t] = float(s)
    return best


def ranking(best):
    """Teams sorted by score, ties broken by name (deterministic)."""
    return sorted(best, key=lambda t: (-best[t], t))


def tiers_of(rank):
    out = {}
    for name, lo, hi in TIERS:
        for t in rank[lo - 1:hi]:
            out[t] = name
    return out


def apply_policy(teams, scores, flags, T, policy):
    keep = np.ones(len(scores), bool)
    hit_rows = [r for r, b in flags if b >= T]
    if policy == "drop_rows":
        keep[hit_rows] = False
    elif policy == "drop_team":
        for t in {teams[r] for r in hit_rows}:
            keep[teams == t] = False
    elif policy != "keep_all":
        raise ValueError(policy)
    return ranking(team_best(teams, scores, keep))


def tier_moves(base, new):
    """Teams whose tier differs (None = no tier or removed)."""
    tb, tn = tiers_of(base), tiers_of(new)
    moved = []
    for t in sorted(set(tb) | set(tn), key=lambda t: (base.index(t) if t in base else 99, t)):
        a, b = tb.get(t), tn.get(t) if t in new else "removed"
        if a != b:
            moved.append("%s: %s -> %s" % (t, a or "none", b or "none"))
    return moved


def podium_str(rank):
    return " > ".join(rank[:3])


def boundary_margins(rank, best, sigma):
    """Score gap between the last team in a tier and the next team, in noise sd units
    (difference of two independent noisy scores has sd sigma * sqrt(2))."""
    out = {}
    for name, lo, hi in TIERS:
        if hi < len(rank):
            gap = best[rank[hi - 1]] - best[rank[hi]]
            out[name] = {"gap": round(gap, 3), "gap_over_noise": round(gap / (sigma * math.sqrt(2)), 2)}
    return out


def podium_probability(teams, scores, flags, T, policy, sigma, n_draws, rng, top=6):
    """P(team on podium) when every row score gets independent N(0, sigma^2) scorer noise."""
    counts = {}
    for _ in range(n_draws):
        noisy = scores + rng.normal(0, sigma, len(scores))
        for t in apply_policy(teams, noisy, flags, T, policy)[:3]:
            counts[t] = counts.get(t, 0) + 1
    return {t: round(c / n_draws, 3) for t, c in sorted(counts.items(), key=lambda kv: -kv[1])[:top]}


def run(seed=7, sigma=0.5, T_ref=20.0, n_draws=300):
    teams, scores, flags = make_board(seed)
    base = apply_policy(teams, scores, flags, math.inf, "keep_all")
    best0 = team_best(teams, scores, np.ones(len(scores), bool))
    thresholds = sorted({b for _, b in flags}, reverse=True)
    sweep = []
    for T in [math.inf] + thresholds:
        row = {"T": "inf" if T == math.inf else T}
        for pol in ("drop_rows", "drop_team"):
            rk = apply_policy(teams, scores, flags, T, pol)
            row[pol] = {"podium": podium_str(rk), "n_tier_moves": len(tier_moves(base, rk))}
        sweep.append(row)

    def breakpoints(pol):
        out, prev = [], base[:3]
        for T in thresholds:
            pod = apply_policy(teams, scores, flags, T, pol)[:3]
            if pod != prev:
                out.append({"T": T, "podium": " > ".join(pod)})
            prev = pod
        return out

    hinge = []
    for r, b in flags:
        rk = apply_policy(teams, scores, [(r, b)], 0.0, "drop_rows")
        hinge.append({"row": r, "team": str(teams[r]), "bits": b,
                      "is_team_best_row": bool(scores[r] == best0[teams[r]]),
                      "podium_changes_alone": rk[:3] != base[:3],
                      "tier_moves_alone": tier_moves(base, rk)})
    rng = np.random.default_rng(seed + 1)
    rk_ref = apply_policy(teams, scores, flags, T_ref, "drop_rows")
    keep_ref = np.ones(len(scores), bool); keep_ref[[r for r, b in flags if b >= T_ref]] = False
    return {"item": "079-prize-tier-sensitivity", "seed": seed, "n_rows": int(len(scores)),
            "n_teams": len(base), "tiers": {n: "%d" % lo if lo == hi else "%d-%d" % (lo, hi) for n, lo, hi in TIERS},
            "flags": ["row %d (%s): %g bits" % (r, teams[r], b) for r, b in flags],
            "baseline": {"podium": podium_str(base), "finalists": ", ".join(base[3:10]),
                         "margins": boundary_margins(base, best0, sigma)},
            "threshold_sweep": sweep,
            "podium_breakpoints": {p: breakpoints(p) for p in ("drop_rows", "drop_team")},
            "single_flag_hinge": hinge,
            "noise": {"scorer_noise_sd": sigma, "reference_T": T_ref,
                      "margins_after_drop_rows": boundary_margins(rk_ref, team_best(teams, scores, keep_ref), sigma),
                      "podium_probability": {
                          "keep_all": podium_probability(teams, scores, flags, math.inf, "keep_all", sigma, n_draws, rng),
                          "drop_rows": podium_probability(teams, scores, flags, T_ref, "drop_rows", sigma, n_draws, rng)}}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--sigma", type=float, default=0.5)
    ap.add_argument("--threshold", type=float, default=20.0)
    a = ap.parse_args()
    print(json.dumps(run(a.seed, a.sigma, a.threshold), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
