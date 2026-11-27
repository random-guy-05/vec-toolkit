"""Toolkit 183: what an E-day label does and does not tell you (toy staging model).

TOY MODEL. Embryos labelled with the same nominal E-day differ in true
developmental age (litter-to-litter and embryo-to-embryo). A morphological
clock such as somite number stages embryos more finely once it is running.
Numbers below (spreads, somite rate, onset) are illustrative, not measured.
"""
import argparse
import json
import math

import numpy as np

DEFAULTS = {
    "sd_litter_days": 0.20,     # shared offset per litter (toy)
    "sd_embryo_days": 0.10,     # per-embryo offset within a litter (toy)
    "somite_onset_day": 7.75,   # toy onset of the somite clock
    "somites_per_day": 12.0,    # toy: about one pair every ~2 h
    "somite_count_sd": 1.0,     # counting / biological noise (toy)
}


def _r(x, d=4):
    return float(round(float(x), d))


def norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def simulate_embryos(rng, nominal_stages, n_litters=1000, per_litter=8, p=DEFAULTS):
    """Return arrays (nominal, true_age, litter_id)."""
    nom, age, lit = [], [], []
    lid = 0
    for s in nominal_stages:
        for _ in range(n_litters):
            off = rng.normal(0, p["sd_litter_days"])
            e = rng.normal(0, p["sd_embryo_days"], per_litter)
            nom.append(np.full(per_litter, s))
            age.append(s + off + e)
            lit.append(np.full(per_litter, lid))
            lid += 1
    return np.concatenate(nom), np.concatenate(age), np.concatenate(lit)


def somites_from_age(rng, age, p=DEFAULTS):
    mean = p["somites_per_day"] * (age - p["somite_onset_day"])
    s = np.round(mean + rng.normal(0, p["somite_count_sd"], np.shape(age)))
    return np.clip(s, 0, None).astype(int)


def age_from_somites(somites, p=DEFAULTS):
    """Invert the toy clock; NaN where no somites (clock not yet informative)."""
    s = np.asarray(somites, float)
    out = p["somite_onset_day"] + s / p["somites_per_day"]
    return np.where(s > 0, out, np.nan)


def p_out_of_order(delta_days, p=DEFAULTS):
    """P(embryo labelled later is truly younger), two embryos from different litters."""
    sd = math.sqrt(2.0 * (p["sd_litter_days"] ** 2 + p["sd_embryo_days"] ** 2))
    return norm_cdf(-delta_days / sd)


def run(seed):
    rng = np.random.default_rng(seed)
    p = DEFAULTS
    stages = [8.0, 8.25, 8.5, 8.75]
    nom, age, lit = simulate_embryos(rng, stages)
    som = somites_from_age(rng, age)
    est = age_from_somites(som)
    ok = ~np.isnan(est)
    rmse_nom = float(np.sqrt(np.mean((nom[ok] - age[ok]) ** 2)))
    rmse_som = float(np.sqrt(np.mean((est[ok] - age[ok]) ** 2)))
    # empirical out-of-order rate for E8.0 vs E8.25, pairs from different litters
    a = age[nom == 8.0]
    b = age[nom == 8.25]
    i = rng.integers(0, a.size, 20000)
    j = rng.integers(0, b.size, 20000)
    mc = float(np.mean(b[j] < a[i]))
    lab85 = age[nom == 8.5]
    return {
        "seed": seed,
        "parameters_toy": p,
        "embryos": int(age.size),
        "true_age_sd_within_label_days": _r(np.std(age - nom)),
        "label_E8.5_true_age_range_days": [_r(lab85.min(), 3), _r(lab85.max(), 3)],
        "label_E8.5_fraction_closer_to_neighbour_label": _r(np.mean(np.abs(lab85 - 8.5) > 0.125)),
        "P_E8.25_younger_than_E8.0": {"monte_carlo": _r(mc), "closed_form": _r(p_out_of_order(0.25))},
        "staging_rmse_days": {"nominal_label": _r(rmse_nom), "somite_clock": _r(rmse_som),
                              "embryos_with_somites": int(ok.sum())},
        "somites_by_label_median": {str(s): float(np.median(som[nom == s])) for s in stages},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
