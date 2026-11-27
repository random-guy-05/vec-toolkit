# Toolkit 018 — Correcting a proxy truth's flattery with analog problems of known truth

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A cheap proxy truth for an unobserved stage is usually built with a modelling assumption, for example the average of the neighbouring stages from another specimen. A method that makes the same assumption agrees with that proxy and is over-rated. If the problem can be recreated at observed stages, where the truth is known, the over-rating can be measured per method and subtracted.

## Why it matters for the next edition
Interpolation and extrapolation tasks have no released truth, so teams build local ones, and methods that share the builder's assumptions look best. Hiding observed stages the same way as the target gives analog problems on which both the proxy error and the true error are computable.

## What the tool does
- `Atlas`: sigmoid gene programmes, specimens A and B observed at every 0.25 stage, target stage 2.25 missing in both. A third specimen C (standing in for the organisers' truth) is used only to score the target.
- Methods predict the target from A: `linear` midpoint, `cubic` midpoint, `copy_previous`. The proxy truth is the linear midpoint of B's neighbours.
- `analog_bias`: for every observed stage `s` with full neighbours, hide it and compute `bias_m = mean(proxy_error_m - true_error_m)`, where the true error uses B's observed profile at `s`.
- `corrected_m(target) = proxy_error_m(target) - bias_m`.
- `simulate`: 40 random atlases, comparing which method each rule picks against the method that is truly best on C.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/018-known-truth-analog/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "example": {
        "n_analog_stages": 6,
        "methods": {
          "linear": {
            "proxy_error": 0.0627,
            "analog_bias": -0.0203,
            "corrected_error": 0.083,
            "real_error": 0.0767
          },
          "cubic": {
            "proxy_error": 0.0639,
            "analog_bias": -0.0097,
            "corrected_error": 0.0736,
            "real_error": 0.0696
          },
          "copy_previous": {
            "proxy_error": 0.1635,
            "analog_bias": -0.0066,
            "corrected_error": 0.1701,
            "real_error": 0.1608
          }
        }
      },
      "over_worlds": {
        "reps": 40,
        "raw_proxy_picks_real_best": 0.05,
        "corrected_picks_real_best": 0.675,
        "mae_raw_vs_real_error": 0.0158,
        "mae_corrected_vs_real_error": 0.0084
      }
    }

## Reading the result
- In the example (6 analog stages) the proxy error ranks linear (0.0627) ahead of cubic (0.0639), but the real error ranks cubic (0.0696) ahead of linear (0.0767). The analog bias is largest for linear (-0.0203), then cubic (-0.0097) and copy (-0.0066). After correction cubic (0.0736) is ahead of linear (0.0830), as in the real errors.
- Over 40 simulated atlases the raw proxy picks the truly best method in 5% of cases and the corrected score in 67.5%.
- The mean absolute gap between each method's estimated and real error falls from 0.0158 to 0.0084.
- The correction fixes the ranking mainly because the bias differs between methods. A common bias to all methods would not change the ranking.

## Use it on your own predictions
    from tool import analog_bias, rmse, METHODS
    # atlas needs: .A, .B (dicts stage -> profile for two specimens), .h (stage step); the target stage absent from both
    bias, n_analogs = analog_bias(atlas)                       # dict method -> mean (proxy error - true error)
    corrected = proxy_error_on_target[m] - bias[m]
Write your own `method_prediction` and `proxy_truth` for the methods and the proxy you actually use, and keep the hidden-stage geometry (gap, neighbours, specimens) the same as for the real target. Report `n_analogs`; with 6 analogs the bias estimate is itself noisy.

## Limits
- The analogs share the target's smoothness, noise and gap by construction. If the real target is different in kind (a stage with a cell type appearing or disappearing), the bias measured at ordinary stages does not transfer.
- It corrects the proxy for the builder's assumption, not for biological differences between specimens beyond what A and B show.
- The simulation scores against specimen C drawn from the same generator, which is optimistic.
- Only three simple methods and a single proxy construction.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
