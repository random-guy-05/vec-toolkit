# Methods Kit 169 — Persistent random walks and mean-squared displacement of migrating cells

**Area:** Developmental models · **Kind:** build · **Runtime:** < 1 s · **Dependencies:** NumPy

Simulate fixed-speed tracks whose directions persist across steps. Compare motion over different time lags with the exact mean-squared displacement of the walk.

**Background** Correlated random walks following Kareiva & Shigesada, Oecologia (1983).

## Where it helps

Compare animal cell trajectories measured by live imaging with a baseline that remembers its direction. Persistent motion can have large short-lag displacements even in a field with no preferred direction.

## How it works

Each turn adds a Gaussian increment with standard deviation σ. Heading correlation after k steps is r^k with r = exp(−σ²/2). The squared displacement over m steps of length ℓ has expectation ℓ²[m + 2 Σ(k=1…m−1)(m−k)r^k].

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/169-persistent-random-walk-msd/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "lags": [
        1,
        4,
        16,
        64
      ],
      "by_angular_sd": {
        "0.35": {
          "empirical_msd": [
            1.0,
            14.85,
            189.04,
            1547.48
          ],
          "expected_msd": [
            1.0,
            14.85,
            189.69,
            1568.08
          ]
        },
        "2.0": {
          "empirical_msd": [
            1.0,
            4.9,
            20.76,
            83.4
          ],
          "expected_msd": [
            1.0,
            4.89,
            20.65,
            83.67
          ]
        }
      }
    }

</details>

## Reading the result

The small turning deviation gives much larger displacements at longer lags. Empirical and expected curves share the same single-step squared displacement because step length is fixed.

## Use it in your own project

Pass equally sampled (tracks, time, 2) coordinate arrays and positive integer lags to the mean_squared_displacement function. Keep lag in frames and convert to time using the acquisition interval. Bootstrap independent specimens or tracks when estimating uncertainty. Trackpy calculates these summaries from tracked-particle tables.

## Limits

The walk assumes independent turns and fixed speed. Drift, confinement, correlated speed, tracking errors and missing frames can also change the measured curve.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
