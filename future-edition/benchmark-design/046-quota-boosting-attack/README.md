# Toolkit 046 — Submission quota versus leak: the boosting attack on a public score

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A public leaderboard that returns a score on the same hidden items for every submission lets someone with enough submissions climb the public score without a model. This item implements the classic "boosting attack" (Blum and Hardt, 2015) on binary calls and shows how the public/private gap grows with the number of submissions allowed.

## Why it matters for the next edition
Perturbation tasks include directional calls (up or down per gene), and several tasks show a public score during the open phase. The submission quota is a design parameter: it sets how many bits of the public truth any participant can extract. This item gives organisers a way to read off a defensible quota, and to see why a final private evaluation matters.

## What the tool does
Truth `y` is n binary calls, split into public and private halves. `boosting_attack(y, public_mask, k, rng)`: submit k random call vectors, keep those with public accuracy above 0.5, and submit their majority vote. It returns public accuracy, private accuracy and the best single random public accuracy. `run_demo(seed)` averages over 30 repetitions with n = 1000 for quotas 1 to 500.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/046-quota-boosting-attack/tool.py --seed 7

## Reference output (seed 7)
    {
      "n_items": 1000,
      "public_items": 500,
      "reps": 30,
      "by_quota": {
        "1": {
          "public_acc": 0.5014,
          "private_acc": 0.4921,
          "gap": 0.0093,
          "best_single_random_public": 0.5014
        },
        "5": {
          "public_acc": 0.5249,
          "private_acc": 0.5047,
          "gap": 0.0201,
          "best_single_random_public": 0.529
        },
        "10": {
          "public_acc": 0.5307,
          "private_acc": 0.502,
          "gap": 0.0287,
          "best_single_random_public": 0.5329
        },
        "25": {
          "public_acc": 0.5533,
          "private_acc": 0.5023,
          "gap": 0.0509,
          "best_single_random_public": 0.5415
        },
        "50": {
          "public_acc": 0.5721,
          "private_acc": 0.5053,
          "gap": 0.0668,
          "best_single_random_public": 0.5504
        },
        "100": {
          "public_acc": 0.6062,
          "private_acc": 0.4998,
          "gap": 0.1064,
          "best_single_random_public": 0.5568
        },
        "250": {
          "public_acc": 0.6527,
          "private_acc": 0.5,
          "gap": 0.1527,
          "best_single_random_public": 0.5594
        },
        "500": {
          "public_acc": 0.7172,
          "private_acc": 0.4986,
          "gap": 0.2186,
          "best_single_random_public": 0.5647
        }
      },
      "reading": "gap grows with quota; private stays ~0.5 because the attack has no model"
    }

## Reading the result
- Private accuracy stays at chance (0.4921 to 0.5053) for every quota: the attack has no model.
- Public accuracy rises with the quota: 0.5014 (k=1), 0.5533 (k=25), 0.6062 (k=100), 0.7172 (k=500). The gap is 0.0093, 0.0509, 0.1064 and 0.2186.
- The majority vote beats the best single random submission once k is large (0.7172 against 0.5647 at k=500), so the leak is not just selection of the luckiest file.
- With 50 submissions the public gap is already 0.0668 on 500 public items.

Mitigation for organisers: cap the number of scored submissions per participant (and per linked group of accounts), keep a private final evaluation on items never shown, round or coarsen public scores (see item 055), and consider a reusable-holdout mechanism (items 054, 056). Report the gap between public and private scores after the phase.

## Use it on your own scorer / predictions
    from tool import boosting_attack
    pub, priv, best = boosting_attack(y, public_mask, k=quota, rng=np.random.default_rng(0))
Set `y` and `public_mask` to the size of your own public and private parts and read the public-minus-private gap as a function of k.

## Limits
- Binary calls with independent random guesses; real scores are continuous and an attacker uses structure, so real leakage can be faster or slower.
- Assumes exact public scores. Coarse or noisy scores need more submissions.
- Says nothing about any live quota; it is a worked example of the general mechanism.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
