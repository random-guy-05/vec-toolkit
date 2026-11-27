# Toolkit 183 — What an embryonic-day label does and does not tell you

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Mouse embryos are labelled by embryonic day (E-day), counted from the day a mating plug is found (noon of that day is often taken as E0.5). Embryos with the same label are not at the same developmental age: litters differ, and so do embryos within a litter. This toy model shows how large that spread is relative to quarter-day steps, and how a morphological clock (somite number) stages embryos more finely.

## Why it matters for the next edition
Temporal and spatial tasks name a target stage, but each real specimen is one embryo with its own true age. If neighbouring labels overlap in true age, a temporal model's error has a floor that no method can remove, and an "E8.25" training specimen can be younger than an "E8.0" one. Knowing this helps you weight specimens, choose interpolation partners, and read differences between specimens with the same label.

## What the tool does
True age = label + litter offset (SD `sd_litter_days`) + embryo offset (SD `sd_embryo_days`). All spreads are invented for illustration.

- The probability that an embryo from a later label (by `delta` days, different litter) is truly younger has the closed form
  `P = Phi(-delta / sqrt(2 * (sd_litter^2 + sd_embryo^2)))`; the tool checks it by Monte Carlo.
- A toy somite clock: somites = `somites_per_day * (age - onset)` + counting noise, rounded and clipped at 0. In mice a new somite pair forms roughly every two hours, hence 12 per day here. Inverting the clock gives an age estimate wherever at least one somite is present.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/183-embryonic-day-staging/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "parameters_toy": {
        "sd_litter_days": 0.2,
        "sd_embryo_days": 0.1,
        "somite_onset_day": 7.75,
        "somites_per_day": 12.0,
        "somite_count_sd": 1.0
      },
      "embryos": 32000,
      "true_age_sd_within_label_days": 0.2224,
      "label_E8.5_true_age_range_days": [
        7.653,
        9.298
      ],
      "label_E8.5_fraction_closer_to_neighbour_label": 0.5637,
      "P_E8.25_younger_than_E8.0": {
        "monte_carlo": 0.2069,
        "closed_form": 0.2146
      },
      "staging_rmse_days": {
        "nominal_label": 0.2114,
        "somite_clock": 0.0865,
        "embryos_with_somites": 30093
      },
      "somites_by_label_median": {
        "8.0": 3.0,
        "8.25": 6.0,
        "8.5": 9.0,
        "8.75": 12.0
      }
    }

## Reading the result
- True age varies by SD 0.2224 days around its label (the model value is sqrt(0.2² + 0.1²) = 0.224).
- Embryos labelled E8.5 span true ages 7.653 to 9.298 days across 8000 simulated embryos, and 56.4% of them are closer to a neighbouring quarter-day label than to their own.
- An "E8.25" embryo is younger than an "E8.0" embryo from another litter with probability 0.2146 (closed form); the Monte Carlo gives 0.2069. The two agree within simulation noise (only 1000 litters per label).
- The somite clock cuts staging error from 0.2114 days (label) to 0.0865 days, for the 30,093 of 32,000 embryos that already have somites.
- Median somite counts step by 3 per quarter day (3, 6, 9, 12 from E8.0 to E8.75).

## Use it on your own predictions
    from tool import p_out_of_order, somites_from_age, age_from_somites, DEFAULTS
    p = dict(DEFAULTS, sd_litter_days=0.15)       # put in spreads you believe for your data
    p_out_of_order(0.25, p)                        # chance two labels are swapped in true age
    age_from_somites(observed_somite_counts, p)    # NaN where no somites yet
If your specimens come with somite counts or another morphological stage, use those to order them before building a temporal model.

## Limits
- All spreads, the somite onset and the rate are illustrative, not measured; real values depend on strain, litter size and lab.
- A somite clock only works while somites are forming and requires the count; other stage measures (for example Theiler stages or morphology scores) exist and are not modelled.
- Litter and embryo offsets are Gaussian and independent here; real variation may be skewed.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
