# Toolkit 190 — Translating a 50–100 skill score back into raw-metric terms

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Many benchmark scores rescale a raw metric so that a reference floor scores 50 and a split-half ceiling scores 100. A skill number then hides how big a raw change it represents, and that differs between metrics. This item inverts the map, shows the raw cost of one skill point on metrics with wide and narrow floor-ceiling gaps, and shows with a toy how a prediction can score above 100.

## Why it matters for the next edition
To decide where to spend effort, you need to know whether one more point on a column is a big or a tiny raw improvement. On a metric whose floor and ceiling are close together, a tiny raw change moves the skill a lot, and so does noise. And a score above 100 does not by itself mean an error or an exploit; it can follow from how the ceiling was built. How the official scorer defines floors and ceilings, and whether it clips, is set by the organisers (see the site and veckit).

## What the tool does

    skill = 50 + 50 (raw - floor) / (ceiling - floor)
    raw   = floor + (skill - 50) (ceiling - floor) / 50
    raw change per skill point = (ceiling - floor) / 50

The sign of `ceiling − floor` handles both "lower is better" distances and "higher is better" similarities. Three invented metrics show wide and narrow gaps.

The above-ceiling toy draws a 400-cell truth and splits it in halves. The ceiling is the distance between the two halves; the floor (a biased baseline) and a large unbiased 1600-cell prediction are compared with the full truth. Distance = RMS difference of per-gene means. Expected squared distances are `2/200 = 0.01` for half against half and `1/1600 + 1/400 ≈ 0.0031` for the prediction, so the prediction is usually closer than the ceiling.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/190-skill-score-translation/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "metrics": {
        "toy_distance_A (lower better)": {
          "floor": 0.8,
          "ceiling": 0.2,
          "example_raw": 0.4925,
          "skill": 75.63,
          "raw_change_per_skill_point": -0.012,
          "raw_needed_for_skill_75": 0.5,
          "raw_needed_for_skill_90": 0.32
        },
        "toy_distance_B (lower better)": {
          "floor": 0.3,
          "ceiling": 0.25,
          "example_raw": 0.2676,
          "skill": 82.43,
          "raw_change_per_skill_point": -0.001,
          "raw_needed_for_skill_75": 0.275,
          "raw_needed_for_skill_90": 0.26
        },
        "toy_similarity_C (higher better)": {
          "floor": 0.4,
          "ceiling": 0.9,
          "example_raw": 0.6939,
          "skill": 79.39,
          "raw_change_per_skill_point": 0.01,
          "raw_needed_for_skill_75": 0.65,
          "raw_needed_for_skill_90": 0.8
        }
      },
      "mean_skill_of_example_row": 79.15,
      "toy_above_ceiling_example": {
        "floor_raw": 0.4877,
        "ceiling_raw": 0.108,
        "unbiased_pred_raw": 0.0596,
        "unbiased_pred_skill": 106.38
      },
      "toy_above_ceiling_fraction_over_100_in_20_draws": 1.0
    }

## Reading the result
- On metric A (floor 0.80, ceiling 0.20), one skill point costs 0.012 in raw distance (`raw_change_per_skill_point` is −0.012 because the distance has to fall); reaching 75 needs 0.5, reaching 90 needs 0.32.
- On metric B (floor 0.30, ceiling 0.25), one point costs only 0.001. A raw change twelve times smaller than on A buys the same point, so B's skill is also twelve times more sensitive to noise.
- On the similarity C (floor 0.40, ceiling 0.90), the raw change per point is +0.01: positive, because higher is better.
- In the above-ceiling toy the ceiling distance is 0.108 and the unbiased prediction's is 0.0596, so it scores 106.38. It scored above 100 in 20 of 20 draws (fraction 1.0).

## Use it on your own predictions
    from tool import skill, raw_from_skill, raw_per_point
    raw_from_skill(80, floor, ceiling)   # raw value a column score of 80 corresponds to
    raw_per_point(floor, ceiling)        # raw change worth one point
You need the floor and ceiling raw values for this; use them only if the organisers publish them, or estimate them locally with the same construction.

## Limits
- Assumes a linear, unclipped map. If the official mapping is non-linear or clipped, the inversion does not apply.
- The floors and ceilings here are invented.
- The above-ceiling toy shows one mechanism (a size mismatch between ceiling and prediction comparisons); others exist.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
