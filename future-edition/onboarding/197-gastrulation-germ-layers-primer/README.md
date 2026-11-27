# Toolkit 197 — Gastrulation and germ layers primer with a toy Markov model

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

In the mouse, gastrulation begins around E6.5, when the primitive streak forms at the posterior side of the epiblast. Epiblast cells ingress through the streak and leave it as mesoderm or definitive endoderm; epiblast cells that do not ingress become ectoderm (neural and surface). Over roughly the next two days the three germ layers are laid down and early organ primordia, such as the cardiac crescent and the first somites, appear. This item gives a short primer and a toy Markov model of that flow.

## Why it matters for the next edition
Temporal tasks around these stages see cell-type composition change fast and non-linearly: some states rise and fall (the streak), others keep accumulating. A linear interpolation of type fractions between two stages misses that curvature, and a cell type can be absent at one training stage and common at the next. The lineage graph also tells you which types can plausibly appear between two observed stages.

## What the tool does
Five states: epiblast, primitive streak, mesoderm, definitive endoderm, ectoderm. Per quarter day (invented rates): epiblast → streak 0.18, epiblast → ectoderm 0.10, streak → mesoderm 0.55, streak → endoderm 0.15; mesoderm, endoderm and ectoderm are absorbing. The expected composition after t steps is

    p_t = p_0 P^t

Sampled cells (2000, each following the chain) match it up to multinomial noise. In the long run the ectoderm share is 0.10 / 0.28 and mesoderm vs endoderm split 0.55 : 0.15 (the tests check both). Proliferation, cell death and extra-embryonic tissues are ignored.

Markers listed (general, none perfectly specific): Pou5f1 and Sox2 (epiblast), T/Brachyury and Mixl1 (streak), Mesp1 (early mesoderm, including cardiac), Foxa2 and Sox17 (definitive endoderm; Sox17 also in visceral endoderm and endothelium), Sox2 and Sox1 (neuroectoderm).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/197-gastrulation-germ-layers-primer/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "toy_rates_per_quarter_day": {
        "epiblast->streak": 0.18,
        "epiblast->ectoderm": 0.1,
        "streak->mesoderm": 0.55,
        "streak->endoderm": 0.15
      },
      "expected_composition": [
        {
          "day": 6.5,
          "epiblast": 1.0,
          "primitive_streak": 0.0,
          "mesoderm": 0.0,
          "definitive_endoderm": 0.0,
          "ectoderm": 0.0
        },
        {
          "day": 7.0,
          "epiblast": 0.518,
          "primitive_streak": 0.184,
          "mesoderm": 0.099,
          "definitive_endoderm": 0.027,
          "ectoderm": 0.172
        },
        {
          "day": 7.5,
          "epiblast": 0.269,
          "primitive_streak": 0.112,
          "mesoderm": 0.282,
          "definitive_endoderm": 0.077,
          "ectoderm": 0.261
        },
        {
          "day": 8.0,
          "epiblast": 0.139,
          "primitive_streak": 0.059,
          "mesoderm": 0.388,
          "definitive_endoderm": 0.106,
          "ectoderm": 0.307
        },
        {
          "day": 8.5,
          "epiblast": 0.072,
          "primitive_streak": 0.031,
          "mesoderm": 0.444,
          "definitive_endoderm": 0.121,
          "ectoderm": 0.331
        }
      ],
      "simulated_vs_expected_max_abs_diff": 0.01,
      "first_day_above_5pct": {
        "epiblast": 6.5,
        "primitive_streak": 6.75,
        "mesoderm": 7.0,
        "definitive_endoderm": 7.25,
        "ectoderm": 6.75
      },
      "markers_general": {
        "epiblast": "Pou5f1 (Oct4), Sox2 (also in neuroectoderm)",
        "primitive_streak": "T (Brachyury), Mixl1",
        "mesoderm": "Mesp1 (early, incl. cardiac), later many lineage-specific genes",
        "definitive_endoderm": "Foxa2, Sox17 (Sox17 also in visceral endoderm and endothelium)",
        "ectoderm": "Sox2, Sox1 (neuroectoderm); surface ectoderm has no single clean marker this early"
      }
    }

## Reading the result
- At E7.0 the toy is 0.518 epiblast, 0.184 streak, 0.099 mesoderm, 0.027 endoderm and 0.172 ectoderm. By E8.5 it is 0.072 epiblast, 0.031 streak, 0.444 mesoderm, 0.121 endoderm and 0.331 ectoderm.
- The streak share peaks early and then falls (0.184 at E7.0, 0.112 at E7.5, 0.059 at E8.0): a transient state that a straight line between two stages cannot represent.
- Order of appearance (first day above 5%): streak and ectoderm at E6.75, mesoderm at E7.0, endoderm at E7.25. That order follows the lineage graph and the rates.
- The simulated cells differ from the closed form by at most 0.01.

## Use it on your own predictions
    from tool import transition_matrix, expected_composition
    P = transition_matrix(to_streak=0.25, streak_to_endo=0.2)
    expected_composition(P, steps=8)
Use it to reason about composition between two observed stages. On real data, compare the type fractions at your training stages and ask whether a straight-line interpolation is plausible for each type.

## Limits
- Rates are invented and constant in time; real rates change and differ along the streak.
- No proliferation (real cell numbers grow quickly), no cell death, no extra-embryonic lineages, no spatial structure.
- Germ-layer boundaries are fuzzier in real single-cell data than five discrete states suggest.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
