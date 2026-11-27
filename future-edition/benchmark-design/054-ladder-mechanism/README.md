# Toolkit 054 — The Ladder mechanism as a leaderboard release rule

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

The Ladder (Blum and Hardt, 2015) releases a new public score only when it beats the best released score by more than a step eta, and otherwise repeats the old one. This item implements the rule and shows that it blunts the boosting attack of item 046 while still tracking an honest team whose real improvements exceed eta.

## Why it matters for the next edition
A public board during the open phase tells participants about the hidden truth with every submission. A release rule limits how much each submission can leak without removing feedback for real progress. It is cheap to implement on the server side, and it can be combined with a submission quota.

## What the tool does
- `Ladder(eta).release(score)`: if `score > best + eta`, set `best = round(score / eta) * eta`; always return `best`.
- `Naive().release(score)`: returns the raw score.
- `boosting_attack(y, k, rng, board)`: k random call vectors, keeping those that raise the released score, then a majority vote.
- `honest_sequence(y, accs, rng, board)`: a team whose true accuracies increase over time.
- `run_demo(seed)`: holdout 2000 binary items, k = 500, eta = 0.01, 20 repetitions.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/054-ladder-mechanism/tool.py --seed 7

## Reference output (seed 7)
    {
      "naive": {
        "attack_final_holdout_acc": 0.6135,
        "attack_board_best": 0.6135,
        "true_acc_of_attack": 0.5
      },
      "ladder": {
        "attack_final_holdout_acc": 0.5165,
        "attack_board_best": 0.53,
        "true_acc_of_attack": 0.5
      },
      "honest_team": {
        "true_accuracies": [
          0.55,
          0.555,
          0.58,
          0.582,
          0.62,
          0.65
        ],
        "ladder_released": [
          0.54,
          0.56,
          0.59,
          0.59,
          0.61,
          0.66
        ]
      },
      "eta": 0.01,
      "holdout_size": 2000,
      "attack_submissions": 500
    }

## Reading the result
- With a naive board the attack, which has true accuracy 0.5, reaches 0.6135 on the holdout.
- With the Ladder it reaches 0.5165 on the holdout and shows 0.53 on the board.
- The honest team's true accuracies [0.55, 0.555, 0.58, 0.582, 0.62, 0.65] come out as released scores [0.54, 0.56, 0.59, 0.59, 0.61, 0.66]: non-decreasing, within about 0.01 of the truth, but the 0.555 and 0.582 improvements are absorbed (the released score repeats), which is the intended loss of feedback.

Mitigation for organisers: release scores on a Ladder with eta matched to the holdout noise (roughly the SD of the score on that holdout), keep the final evaluation on separate data, and tell participants the rule. The released value is quantised to eta, so ties and ordering follow from eta.

## Use it on your own scorer / predictions
    from tool import Ladder
    board = Ladder(eta=0.01)
    shown = board.release(raw_holdout_score)     # call once per scored submission
The class assumes higher is better; negate a distance before releasing.

## Limits
- Binary-accuracy attack, one particular attack; the guarantee in the literature is for a bounded number of released improvements and is asymptotic, not a promise for any real board.
- The attack here is a simple adaptation to the Ladder; a smarter one may leak more.
- eta is a tuning choice trading honest feedback for protection. A single Ladder is per participant in this demo; shared accounts break the assumption.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
