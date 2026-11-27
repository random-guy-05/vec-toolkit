# Toolkit 055 — Score rounding as a defence: how many decimals, and why a floor clip is not enough

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Rounding returned scores is an obvious way to limit what each submission leaks. This item tests it against the least-squares recovery attack of item 045 on a smooth quadratic metric, and measures what rounding costs honest teams in ties and rank agreement.

## Why it matters for the next edition
Boards typically show scores to several decimals. How many are needed for honest teams, and how much protection does coarser rounding give? The answer depends on the metric: for a smooth quadratic one the protection is weak, and the cost to honest ranking is real.

## What the tool does
- `reported(x, t, decimals, a, b, floor)`: the score `a - b||x - t||^2`, optionally clipped below at `floor`, rounded.
- `recover(X, s)`: least-squares recovery of hidden `t`.
- `attack_rmse(t, decimals, scale, k, rng, floor)`: recovery error with k probes of spread `scale`.
- `honest_cost(decimals, rng)`: Kendall tau between rounded and exact scores for 30 close honest teams, and the fraction of tied pairs.
- `run_demo(seed)`: decimals 6, 3, 2, 1, 0; probe scales 1 and 30; 30 probes; a 5-dimensional hidden target (no-information RMSE 1.0).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/055-score-rounding-defence/tool.py --seed 7

## Reference output (seed 7)
    {
      "hidden_dims": 5,
      "probes": 30,
      "prior_rmse": 1.0,
      "by_decimals": {
        "decimals=6": {
          "attack_rmse_probe_scale_1": 0.0,
          "attack_rmse_probe_scale_30": 0.0,
          "attack_rmse_probe_scale_30_with_floor0": 11.7579,
          "honest_rank_tau": 1.0,
          "honest_tied_pairs": 0.0
        },
        "decimals=3": {
          "attack_rmse_probe_scale_1": 3.1e-05,
          "attack_rmse_probe_scale_30": 1e-06,
          "attack_rmse_probe_scale_30_with_floor0": 10.879,
          "honest_rank_tau": 0.9993,
          "honest_tied_pairs": 0.0015
        },
        "decimals=2": {
          "attack_rmse_probe_scale_1": 0.000245,
          "attack_rmse_probe_scale_30": 9e-06,
          "attack_rmse_probe_scale_30_with_floor0": 11.3906,
          "honest_rank_tau": 0.994,
          "honest_tied_pairs": 0.012
        },
        "decimals=1": {
          "attack_rmse_probe_scale_1": 0.0026,
          "attack_rmse_probe_scale_30": 8.1e-05,
          "attack_rmse_probe_scale_30_with_floor0": 9.7197,
          "honest_rank_tau": 0.9415,
          "honest_tied_pairs": 0.1135
        },
        "decimals=0": {
          "attack_rmse_probe_scale_1": 0.024884,
          "attack_rmse_probe_scale_30": 0.000946,
          "attack_rmse_probe_scale_30_with_floor0": 10.3938,
          "honest_rank_tau": 0.6753,
          "honest_tied_pairs": 0.5418
        }
      }
    }

## Reading the result
- Rounding does little against this attack. Even at 0 decimals the recovery RMSE is 0.024884 with probes of scale 1, against a no-information RMSE of 1.0. At 1 decimal it is 0.0026.
- Far probes (scale 30) defeat rounding: RMSE 0.000946 at 0 decimals, because far points amplify the signal relative to the rounding step.
- Clipping the reported score at 0 makes the far probes uninformative (RMSE 9.7 to 11.8 with the far-probe attack, worse than no information because the fit is poisoned by clipped values). An attacker would simply return to near probes, whose recovery error is the scale-1 column. So the floor stops one version of the attack, not the attack.
- The cost to honest teams is real: at 0 decimals rank tau is 0.6753 and 0.5418 of pairs of close teams tie. At 1 decimal tau is 0.9415 with 0.1135 ties; at 2 decimals 0.994 and 0.012.

Mitigation for organisers: do not rely on rounding alone. Coarse rounding costs honest ranking much more than it costs a probing attacker here. Combine a modest rounding (choose the decimals from `honest_cost` on your own score scale) with a quota (item 046), a release rule (item 054), a clip that makes far-from-truth probes uninformative, and a private final evaluation. Added noise or a randomised release is another option that this item does not test.

## Use it on your own scorer / predictions
    from tool import reported, honest_cost
    tau, ties = honest_cost(decimals=1, rng=np.random.default_rng(0))
Replace the toy score with your own scorer's returned values to measure the tie fraction at your display precision.

## Limits
- Metric is an exact quadratic with known `a` and `b`; real metrics are not, and attack error on them would be larger.
- Probes are random Gaussian points; an adaptive attacker would do better.
- Honest teams are modelled as 30 close points around the target.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
