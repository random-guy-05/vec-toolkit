# Toolkit 056 — Thresholdout: a reusable holdout for a validation endpoint

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

If analysts can query a holdout many times and use the answers to choose what to do next, the holdout stops being a fair test. Thresholdout (Dwork et al., 2015) answers with the training value unless training and holdout disagree by more than a noisy threshold, and adds noise when it does reveal holdout information. This item implements it and runs the classic no-signal experiment.

## Why it matters for the next edition
Any validation endpoint, public board or "check my file" service lets participants adapt to the held-out set. The no-signal experiment is the cleanest way to see how large the resulting optimism is and whether a candidate mechanism removes it, before the mechanism is used on real data.

## What the tool does
`Thresholdout(train, holdout, threshold, sigma, rng).query(phi)` takes a function `phi` that maps a data matrix to per-row values and returns an estimate of its mean on the holdout. It computes the training mean `a` and holdout mean `b`. If `|a - b|` exceeds a noisy threshold, it returns `b` plus Laplace noise and redraws the threshold; otherwise it returns `a`. `experiment(...)` uses random labels and 1000 noise features, selects the 100 features whose correlation sign agrees between training and the (answered) holdout, and reports the accuracy of the resulting classifier on training, the reported holdout, and a fresh sample.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/056-thresholdout-reusable-holdout/tool.py --seed 7

## Reference output (seed 7)
    {
      "naive": {
        "train_acc": 0.718,
        "reported_holdout_acc": 0.5987,
        "fresh_data_acc": 0.504,
        "holdout_minus_fresh": 0.0947
      },
      "thresholdout": {
        "train_acc": 0.7383,
        "reported_holdout_acc": 0.5178,
        "fresh_data_acc": 0.4996,
        "holdout_minus_fresh": 0.0182
      },
      "setup": {
        "n_per_split": 1000,
        "features": 1000,
        "selected": 100,
        "reps": 8,
        "threshold": 0.1265,
        "sigma": 0.005,
        "true_signal": "none (labels random)"
      }
    }

## Reading the result
- There is no signal (random labels), so fresh-data accuracy is about 0.5 in both cases (0.504 and 0.4996).
- With raw holdout answers the reported holdout accuracy is 0.5987, an optimism of 0.0947 over fresh data, from nothing but feature selection against the holdout.
- With Thresholdout the reported holdout accuracy is 0.5178, an optimism of 0.0182.
- Training accuracy is 0.718 and 0.7383: the analyst still overfits training, which is what the mechanism is designed to tolerate.

Mitigation for organisers: answer validation queries through a mechanism with a budget (Thresholdout, or the Ladder of item 054), and keep a final evaluation on data that is never queried. Choose the threshold and noise from the holdout size and the number of queries you allow.

## Use it on your own scorer / predictions
    from tool import Thresholdout
    th = Thresholdout(train_matrix, holdout_matrix, threshold=4/np.sqrt(n), sigma=0.005, rng=np.random.default_rng(0))
    est = th.query(lambda D: per_row_statistic(D))
The statistic must be a bounded per-row value (for example per-row correctness or a bounded loss). `th.overfit_detections` counts how often the holdout was revealed; the guarantees hold only for a limited number of such reveals.

## Limits
- The experiment is a classical one with random labels; real validation endpoints have structure.
- The setting uses training and holdout of the same size and exchangeable rows. Specimen-structured data, where rows are not exchangeable, would need group-level queries.
- Eight repetitions; the numbers are indicative, not tight estimates.
- Parameters (threshold 0.1265, sigma 0.005) were chosen for the demo.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
