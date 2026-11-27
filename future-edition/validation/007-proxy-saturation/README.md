# Toolkit 007 — Detecting where a proxy flattens near the top

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Local proxies often flatten near the top of the score range, exactly where finalists live. There, a small proxy difference stands for a large real difference, and the proxy's own noise becomes a large real-score noise. This item measures the local gain around each candidate from anchors and flags candidates in the flat region.

## Why it matters for the next edition
Skill scores are capped by the split-half ceiling, and metrics such as distribution distances compress near it. A team comparing two strong candidates on a flattened proxy is comparing numbers that carry little information. Knowing the local gain says how much to trust a close comparison.

## What the tool does
- `local_gain(x_anchor, y_anchor, x_at, k)`: least-squares slope `dy/dx` of real score on proxy over the `k` anchors nearest to `x_at` in proxy value.
- `global_gain`: the slope over all anchors.
- `saturation_report`: for each candidate, the local gain, `implied_real_sd = |gain| * proxy_noise_sd`, and a flag `saturated` when `|local gain| > ratio * |global gain|` (default ratio 2.5, k = 7).
- Synthetic proxy: `80 - 40 exp(-(real - 50)/10)`, which rises and flattens toward 80; 20 anchors; proxy noise sd 0.4. `true_gain` is the analytic `dy/dx` for comparison.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/007-proxy-saturation/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "proxy_noise_sd": 0.4,
      "global_gain": 1.2839,
      "k_nearest": 7,
      "flag_ratio": 2.5,
      "candidates": [
        {
          "proxy": 65.2848,
          "local_gain": 1.2078,
          "implied_real_sd": 0.4831,
          "saturated": false,
          "hidden_real": 60.0,
          "analytic_gain": 0.6796
        },
        {
          "proxy": 74.5866,
          "local_gain": 3.3815,
          "implied_real_sd": 1.3526,
          "saturated": true,
          "hidden_real": 70.0,
          "analytic_gain": 1.8473
        },
        {
          "proxy": 78.0085,
          "local_gain": 4.6091,
          "implied_real_sd": 1.8436,
          "saturated": true,
          "hidden_real": 80.0,
          "analytic_gain": 5.0214
        },
        {
          "proxy": 79.1052,
          "local_gain": 9.5215,
          "implied_real_sd": 3.8086,
          "saturated": true,
          "hidden_real": 88.0,
          "analytic_gain": 11.1753
        }
      ]
    }

## Reading the result
- The global gain is 1.28 real points per proxy point. Local gains for the four candidates (real scores 60, 70, 80, 88) are 1.21, 3.38, 4.61 and 9.52, and the last three are flagged.
- The implied real-score noise (gain times proxy noise sd 0.4) grows from 0.48 points at the lowest candidate to 3.81 at the top one. The same proxy noise therefore blurs the top candidates about 8 times more than the lowest.
- The local estimates are rough. The analytic gains are 0.68, 1.85, 5.02 and 11.18. The first two are overestimated by almost a factor of 2 and the rest underestimated by 8 to 15% (anchors are sparse in the flat region, 7 neighbours are noisy, and a local line over a curve is biased). Read the output as "this region is much flatter", not as a precise gain.
- The flag threshold of 2.5 was chosen by hand. It misses mild saturation.

## Use it on your own predictions
    from tool import saturation_report, local_gain, global_gain
    rep = saturation_report(x_anchor, y_anchor, x_candidates, proxy_noise_sd, k=7, ratio=2.5)
    # rep["candidates"][i]: proxy, local_gain, implied_real_sd, saturated
`proxy_noise_sd` is the proxy's file-to-file mismatch in proxy units (for example from the residuals in item 006 divided by the slope). Anchors should include some near the candidates; `local_gain` uses the nearest `k` in proxy value, so with no anchors nearby it reports the gain of whatever is closest.

## Limits
- Needs anchors in the flat region. Without any, saturation is invisible.
- The local line uses 7 points by default and is noisy; the demo's first two candidates are off by a factor of about 2.
- It treats proxy noise as constant, and the relation as monotone.
- Gains are estimated with the noise in `x`, which biases slopes toward zero in the flat region, where the noise matters most.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
