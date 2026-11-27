"""Toolkit 188: Cre/loxP conditional knockouts - who is actually knocked out? (toy simulation)

TOY MODEL. Cre is expressed in a lineage (fraction f of sampled cells). In each
Cre+ cell each floxed allele is excised independently with probability p, at a
time spread uniformly over the last T days; protein made from an excised allele
decays with a half-life h (perdurance). A downstream gene responds linearly to
the remaining protein, keeping 10% basal expression (response_gain = 0.9).
The simulation shows why a conditional knockout's whole-tissue effect is diluted, and why a recombination reporter is not proof
that the target gene was deleted in the same cell.

Closed forms (each allele contributes half the protein):
    fraction homozygous-deleted = f p^2
    mean protein = 1 - f p (1 - D),  D = (h / (T ln2)) (1 - exp(-T ln2 / h))
"""
import argparse
import json
import math

import numpy as np

PARAMS = {"n_cells": 20000, "f_lineage": 0.3, "p_allele": 0.8, "p_reporter": 0.9,
          "window_days": 1.0, "half_life_days": 0.25, "response_gain": 0.9}


def _r(x, d=4):
    return float(round(float(x), d))


def mean_decay(T, h):
    k = math.log(2) / h
    return (1 - math.exp(-k * T)) / (k * T)


def simulate(rng, p=PARAMS):
    n = p["n_cells"]
    lineage = rng.random(n) < p["f_lineage"]
    exc = (rng.random((n, 2)) < p["p_allele"]) & lineage[:, None]
    reporter = lineage & (rng.random(n) < p["p_reporter"])
    t_since = rng.uniform(0, p["window_days"], (n, 2))
    remaining = np.where(exc, np.exp(-math.log(2) * t_since / p["half_life_days"]), 1.0)
    protein = 0.5 * remaining.sum(1)
    downstream = 1.0 + p["response_gain"] * (protein - 1.0)  # 1 = wild-type level
    return {"lineage": lineage, "alleles_excised": exc.sum(1), "reporter": reporter,
            "protein": protein, "downstream": downstream}


def expected(p=PARAMS):
    D = mean_decay(p["window_days"], p["half_life_days"])
    f, a = p["f_lineage"], p["p_allele"]
    return {"homozygous_deleted": f * a * a, "heterozygous": f * 2 * a * (1 - a),
            "mean_protein": 1 - f * a * (1 - D), "mean_decay_factor_D": D,
            "P_homozygous_given_reporter": a * a}


def summarise(sim, p=PARAMS):
    hom = sim["alleles_excised"] == 2
    het = sim["alleles_excised"] == 1
    lin = sim["lineage"]
    rep = sim["reporter"]
    lfc = lambda x: math.log2(max(float(np.mean(x)), 1e-9))
    return {
        "fraction_homozygous_deleted": _r(hom.mean()),
        "fraction_heterozygous": _r(het.mean()),
        "mean_protein_whole_sample": _r(sim["protein"].mean()),
        "P_homozygous_given_reporter_positive": _r(hom[rep].mean()),
        "downstream_log2FC_vs_wildtype": {
            "whole_sample": _r(lfc(sim["downstream"])),
            "cre_lineage_only": _r(lfc(sim["downstream"][lin])),
            "homozygous_deleted_only": _r(lfc(sim["downstream"][hom])),
        },
    }


def run(seed):
    rng = np.random.default_rng(seed)
    sim = simulate(rng)
    no_perdurance = simulate(np.random.default_rng(seed), dict(PARAMS, half_life_days=1e-6))
    return {"seed": seed, "parameters_toy": PARAMS,
            "expected_closed_form": {k: _r(v) for k, v in expected().items()},
            "simulated": summarise(sim),
            "simulated_without_perdurance": summarise(no_perdurance)["downstream_log2FC_vs_wildtype"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
