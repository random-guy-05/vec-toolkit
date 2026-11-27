# Toolkit 064 — Do two accounts submit minutes apart, in a fixed order, again and again?

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

If account B keeps starting a submission session a few minutes after account A, in that order and on many occasions, the timing is unlikely to be chance. This item tests every ordered pair of accounts with an exact binomial null, with a Bonferroni correction over all pairs. Accounts here are synthetic.

## Why it matters for the next edition
Timestamps are public on some boards. Close, ordered timing is a plausible sign of coordination, but it is also what a team does when one person submits a file and a colleague follows with another, and public timing cannot show whether two accounts share a person, a shared recipe, or only a time zone. Flags are evidence for a human review, not proof.

## What the tool does
- `session_starts(t, gap=90)`: groups an account's submissions into sessions; a new session starts after a gap of 90 minutes or more.
- `session_test(ta, tb, w)`: counts the sessions of B that start within `w` minutes after some submission of A. Under the null, B's sessions land independently and uniformly, so each lands in A's follow windows with probability `q = |union of A's windows| / T`, and the count is `Binomial(n_sessions_B, q)`. Tiny p-values are exact, which a Bonferroni threshold over hundreds of pairs needs.
- `scan(events, w)`: all ordered pairs, sorted by p, with `significant = p * m <= 0.05`, and the median lag.
- `exact_shift_null`: the exact distribution under a single circular shift of B's whole timeline, for comparison. Its smallest p-value is about `w/T`, so it can never pass the Bonferroni threshold.
- The synthetic board has 27 accounts over 30 days; three of them (`G1`, `G2`, `G3`) submit in that order in 8 bursts, 2 to 6 minutes apart.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/064-submission-cadence/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_accounts": 27,
      "window_min": 10.0,
      "ordered_pairs_tested": 702,
      "bonferroni_threshold": 7.12e-05,
      "top_pairs": [
        {
          "from": "G2",
          "to": "G3",
          "sessions_following": 8,
          "b_sessions": 10,
          "expected": 0.032,
          "p_session": 5.44e-19,
          "significant": true,
          "median_lag_min": 4.2,
          "p_single_shift": 0.000158
        },
        {
          "from": "G1",
          "to": "G2",
          "sessions_following": 8,
          "b_sessions": 10,
          "expected": 0.033,
          "p_session": 6.16e-19,
          "significant": true,
          "median_lag_min": 4.52,
          "p_single_shift": 0.000145
        },
        {
          "from": "G1",
          "to": "G3",
          "sessions_following": 6,
          "b_sessions": 10,
          "expected": 0.033,
          "p_session": 2.64e-13,
          "significant": true,
          "median_lag_min": 7.5,
          "p_single_shift": 0.000195
        },
        {
          "from": "acct-17",
          "to": "acct-08",
          "sessions_following": 1,
          "b_sessions": 8,
          "expected": 0.018,
          "p_session": 0.0178,
          "significant": false,
          "median_lag_min": 6.33,
          "p_single_shift": 0.0422
        },
        {
          "from": "acct-07",
          "to": "acct-20",
          "sessions_following": 1,
          "b_sessions": 10,
          "expected": 0.019,
          "p_session": 0.0184,
          "significant": false,
          "median_lag_min": 8.39,
          "p_single_shift": 0.0354
        },
        {
          "from": "G1",
          "to": "acct-11",
          "sessions_following": 1,
          "b_sessions": 6,
          "expected": 0.02,
          "p_session": 0.0196,
          "significant": false,
          "median_lag_min": 6.36,
          "p_single_shift": 0.068
        }
      ],
      "significant_chain": [
        [
          "G2",
          "G3"
        ],
        [
          "G1",
          "G2"
        ],
        [
          "G1",
          "G3"
        ]
      ],
      "planted_order": [
        "G1",
        "G2",
        "G3"
      ]
    }

## Reading the result
- 702 ordered pairs are tested, so the Bonferroni threshold is 7.12e-05.
- `G2 -> G3` (8 of 10 sessions follow, expected 0.032; p = 5.44e-19; median lag 4.2 min), `G1 -> G2` (8 of 10; p = 6.16e-19; lag 4.52 min) and `G1 -> G3` (6 of 10; p = 2.64e-13; lag 7.5 min) are significant. The chain matches the planted order. The reverse directions are not significant.
- The next-best pairs (`acct-17 -> acct-08`, `acct-07 -> acct-20`, `G1 -> acct-11`) have p about 0.018 to 0.02 after a single follow, not close to the threshold.
- `p_single_shift` for the top pairs (0.000145 to 0.000195) is above the Bonferroni threshold: the single-shift null is too coarse to pass a threshold set by 702 pairs. The session null can, at the price of assuming that sessions are uniformly random in time.

## Use it on your own predictions
    import numpy as np
    from tool import scan
    # events: {account: np.array of submission times in minutes since the board opened}
    rows, m = scan(events, w=10.0)
    for r in rows[:5]: print(r)

Set `T_MIN` in `tool.py` to your observation period, in minutes. The window `w` is a choice; try several and report all.

## Limits
- The null treats sessions as uniform over time. Real submissions cluster around deadlines, working hours and board events, which can make unrelated accounts look coordinated. Use a null that respects those patterns before drawing any conclusion.
- Timing evidence says nothing about the contents of the files, and cannot separate a shared account, shared recipe, shared office, or a public notebook that many people run at the same time.
- Needs timestamps; many boards publish dates only.
- A significant pair is a reason to look at other evidence, not a finding.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
