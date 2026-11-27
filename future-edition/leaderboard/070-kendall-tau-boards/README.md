# Toolkit 070 — Do two boards rank teams the same way?

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

Boards in one challenge share teams but not metrics. Whether a team that is strong on one board is also strong on another is a question about rank agreement. This item gives Kendall's tau-b (which handles ties from lattice-valued scores), a permutation p-value, a team-bootstrap interval and top-k overlap for every pair of boards. Teams are invented.

## Why it matters for the next edition
If boards agree closely, one of them is redundant for ranking. If they agree weakly, an overall winner depends on how they are combined (see the aggregation item). A board with a k/n-valued metric ties often, which a naive tau mishandles. Organisers can check board agreement before deciding on weights, and participants can see whether a good result on one task predicts another.

## What the tool does
`counts(x, y)` returns concordant pairs C, discordant pairs D, and pairs tied only in x (Tx) or only in y (Ty). Then

`tau_b = (C - D) / sqrt((C + D + Tx) * (C + D + Ty))`.

`permutation_p` permutes one board's scores across teams (999 permutations, two-sided). `bootstrap_ci` resamples teams with replacement (500 draws, 95% interval). `topk_overlap` is the share of the top k teams that two boards share. The synthetic data has 20 teams and four boards driven by a common latent skill with different weights; the last board takes only values k/12 and ties often.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/070-kendall-tau-boards/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_teams": 20,
      "pairs": [
        {
          "boards": [
            "temporal",
            "heart"
          ],
          "tau_b": 0.3684,
          "tau_a": 0.3684,
          "concordant": 130,
          "discordant": 60,
          "ties_x_only": 0,
          "ties_y_only": 0,
          "perm_p": 0.025,
          "boot_ci95": [
            0.02,
            0.67
          ],
          "top5_overlap": 0.4
        },
        {
          "boards": [
            "temporal",
            "embryo"
          ],
          "tau_b": 0.4421,
          "tau_a": 0.4421,
          "concordant": 137,
          "discordant": 53,
          "ties_x_only": 0,
          "ties_y_only": 0,
          "perm_p": 0.008,
          "boot_ci95": [
            0.064,
            0.69
          ],
          "top5_overlap": 0.6
        },
        {
          "boards": [
            "temporal",
            "perturb_lattice"
          ],
          "tau_b": 0.2911,
          "tau_a": 0.2737,
          "concordant": 110,
          "discordant": 58,
          "ties_x_only": 0,
          "ties_y_only": 22,
          "perm_p": 0.093,
          "boot_ci95": [
            0.021,
            0.562
          ],
          "top5_overlap": 0.2
        },
        {
          "boards": [
            "heart",
            "embryo"
          ],
          "tau_b": 0.1474,
          "tau_a": 0.1474,
          "concordant": 109,
          "discordant": 81,
          "ties_x_only": 0,
          "ties_y_only": 0,
          "perm_p": 0.364,
          "boot_ci95": [
            -0.208,
            0.489
          ],
          "top5_overlap": 0.4
        },
        {
          "boards": [
            "heart",
            "perturb_lattice"
          ],
          "tau_b": 0.2127,
          "tau_a": 0.2,
          "concordant": 103,
          "discordant": 65,
          "ties_x_only": 0,
          "ties_y_only": 22,
          "perm_p": 0.225,
          "boot_ci95": [
            -0.036,
            0.494
          ],
          "top5_overlap": 0.4
        },
        {
          "boards": [
            "embryo",
            "perturb_lattice"
          ],
          "tau_b": 0.1791,
          "tau_a": 0.1684,
          "concordant": 100,
          "discordant": 68,
          "ties_x_only": 0,
          "ties_y_only": 22,
          "perm_p": 0.296,
          "boot_ci95": [
            -0.217,
            0.528
          ],
          "top5_overlap": 0.4
        }
      ]
    }

## Reading the result
- `temporal` vs `heart`: tau-b 0.3684 (C = 130, D = 60), permutation p 0.025, interval [0.02, 0.67], top-5 overlap 0.4. Positive and nominally significant, but the interval is wide with 20 teams.
- `temporal` vs `embryo`: tau-b 0.4421, p 0.008, interval [0.064, 0.69]. This is the strongest pair; the board with the highest latent weight agrees best with the others.
- `heart` vs `embryo`: tau-b 0.1474, p 0.364, interval [-0.208, 0.489]. Both load on the same latent skill, but with 20 teams and this noise, agreement is not distinguishable from none.
- Pairs with the lattice board have 22 pairs tied only on that board. For `temporal` vs `perturb_lattice`, tau-b is 0.2911 and tau-a 0.2737: tau-a counts tied pairs as no information, tau-b rescales for them. The p-value is 0.093.
- With six comparisons, one p below 0.05 is expected by chance about a quarter of the time; the two small p-values here come from boards that are correlated by construction.

## Use it on your own predictions
    import numpy as np
    from tool import tau_b, permutation_p, bootstrap_ci, topk_overlap
    # x, y: scores of the same teams, in the same order, on two boards
    rng = np.random.default_rng(0)
    t = tau_b(x, y); p = permutation_p(x, y, 999, rng); ci = bootstrap_ci(x, y, 500, rng)

Align teams by name first; use only teams that appear on both boards. The `BOARDS` names in `tool.py` are the demo's.

## Limits
- Pairwise tests on a small number of teams have little power, as the wide intervals show. Do not read a non-significant tau as "the boards disagree".
- No multiple-comparison correction is applied.
- The permutation null treats teams as exchangeable; teams that submit to both boards with the same method are not independent draws of "skill".
- Tau measures order agreement. It does not say anything about whether score gaps match.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
