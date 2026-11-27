# Toolkit 068 — Shared recipe or shared account? What public rows can and cannot tell

**Area:** Leaderboard analytics and integrity · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

Two board rows can be related in four ways: independent recipes, the same recipe with a different random seed, the same recipe with a fixed seed, or one output file uploaded from two accounts. This item simulates all four on a synthetic board and shows what the public numbers look like in each. Two of the four are indistinguishable. Teams here are invented.

## Why it matters for the next edition
Exact ties are strong evidence that two rows came from the same output. They are not evidence about who uploaded it. A published recipe or notebook with a fixed seed will give every user the same row, and that is a design decision organisers can see coming (fixed seeds, public baselines, shared starter code). Any integrity review has to say this out loud, or it turns a property of the benchmark into an accusation.

## What the tool does
`recipe_output(recipe, seed)` is deterministic: the same `(recipe, seed)` gives the same row, as a seeded pipeline would. For each scenario pair, `observables(a, b, board)` reports what a board shows:
- `exact_ties`: how many of six metrics match to four decimals;
- `tie_bits`: the evidence from those ties, `sum log2(N / multiplicity)`;
- `profile_cosine`: cosine of the two rows after centring by the board median and scaling by MAD;
- `max_abs_diff`.
A second experiment draws 200 independent pairs and 200 same-recipe pairs and compares their profile cosines.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/068-recipe-vs-account/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_background_rows": 60,
      "scenarios": {
        "independent": {
          "exact_ties": 0,
          "tie_bits": 0.0,
          "profile_cosine": 0.0071,
          "max_abs_diff": 12.0502
        },
        "recipe_new_seed": {
          "exact_ties": 0,
          "tie_bits": 0.0,
          "profile_cosine": 0.9675,
          "max_abs_diff": 2.8522
        },
        "recipe_same_seed": {
          "exact_ties": 6,
          "tie_bits": 29.73,
          "profile_cosine": 1.0,
          "max_abs_diff": 0.0
        },
        "one_file_two_accounts": {
          "exact_ties": 6,
          "tie_bits": 29.73,
          "profile_cosine": 1.0,
          "max_abs_diff": 0.0
        }
      },
      "same_seed_recipe_indistinguishable_from_one_file": true,
      "profile_cosine_over_200_pairs": {
        "independent_median": 0.04,
        "recipe_new_seed_median": 0.978,
        "independent_q95": 0.689,
        "recipe_new_seed_q05": 0.886
      }
    }

## Reading the result
- Independent recipes: 0 ties, cosine 0.0071, largest difference 12.05.
- Same recipe, new seed: 0 exact ties and cosine 0.9675. The rows are close in shape but never tie.
- Same recipe and same seed, and one file uploaded twice: both show 6 of 6 ties, 29.73 bits, cosine 1.0 and difference 0.0. The output dictionary says `same_seed_recipe_indistinguishable_from_one_file: true`. No public number separates these two cases.
- Over 200 random pairs, the median cosine is 0.04 for independent recipes and 0.978 for the same recipe with new seeds. Their tails overlap with unrelated pairs: the 95th percentile of independent pairs is 0.689, and the 5th percentile of same-recipe pairs is 0.886.
- A profile cosine near 1 is evidence of a shared recipe (or a recipe family), not of a shared account. 29.73 bits is evidence of a shared output.

## Use it on your own predictions
    from tool import observables, profile, cosine
    # board: rows x metrics array; a, b: the two rows you want to compare
    print(observables(a, b, board))

The six-column `METRICS` list is the demo's. The tool is a way to think about evidence: if a candidate pair has identical rows, ask whether the recipe is public and deterministic before anything else. Whether submitting a public recipe from several accounts is allowed depends on the rules; check the official rules page.

## Limits
- Synthetic recipes: each recipe is a fixed point in metric space plus seed noise. Real pipelines have structure this does not capture.
- It takes the pair of rows as given; it does not search the board for candidates (see the tie and copy items).
- The cosine uses the board's median and MAD as the reference. A small board gives a noisy reference.
- Nothing here distinguishes shared recipe from shared account, and nothing public can. Extra evidence (what the rules allow, who consented to what) comes from outside the board.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
