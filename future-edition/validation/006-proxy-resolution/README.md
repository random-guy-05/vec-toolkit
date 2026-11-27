# Toolkit 006 — How small a score gap can a local proxy still order correctly?

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When two of your candidate files differ by one point on the local proxy, is the better one really better on the board? That depends on the proxy's noise relative to its slope. This item estimates, from anchors, the smallest real-score gap that the proxy orders correctly 90% of the time.

## Why it matters for the next edition
Late in a challenge, candidates are close and scored submissions are limited. A team that knows its proxy cannot separate files closer than about 3 points will not waste a submission on a 1-point tweak, and will not trust a local ranking inside that band.

## What the tool does
Model: `proxy = a + b * real + e`, with file-specific mismatch `e ~ N(0, s^2)`. Two files whose real scores differ by `g` are ordered correctly with probability `Phi(|b| g / (s sqrt 2))` (`model_concordance`). The gap where this reaches `p` is

    Delta_p = z_p * sqrt(2) * s / |b|        (z_0.9 = 1.2816)

`estimate_from_anchors` fits `b` and `s` (residual sd, ddof 2) from anchors and returns `Delta_p`. `concordance_by_gap` checks the model on a pool of 300 other files by binning all pairs by real gap and counting correctly ordered pairs.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/006-proxy-resolution/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "true_slope": 0.6,
      "true_noise_sd": 1.2,
      "true_delta90": 3.6248,
      "estimated_from_anchors": {
        "n_anchors": 10,
        "slope": 0.6495,
        "noise_sd": 1.0239,
        "delta": 2.8575
      },
      "pool_check": [
        {
          "gap_lo": 0,
          "gap_hi": 1,
          "pairs": 2966,
          "concordance": 0.5775,
          "model": 0.5702
        },
        {
          "gap_lo": 1,
          "gap_hi": 2,
          "pairs": 2864,
          "concordance": 0.7102,
          "model": 0.7021
        },
        {
          "gap_lo": 2,
          "gap_hi": 3,
          "pairs": 2693,
          "concordance": 0.8214,
          "model": 0.8116
        },
        {
          "gap_lo": 3,
          "gap_hi": 4,
          "pairs": 2656,
          "concordance": 0.8931,
          "model": 0.892
        },
        {
          "gap_lo": 4,
          "gap_hi": 6,
          "pairs": 4998,
          "concordance": 0.9658,
          "model": 0.9615
        },
        {
          "gap_lo": 6,
          "gap_hi": 8,
          "pairs": 4583,
          "concordance": 0.9948,
          "model": 0.9933
        },
        {
          "gap_lo": 8,
          "gap_hi": 12,
          "pairs": 7931,
          "concordance": 0.9995,
          "model": 0.9998
        }
      ]
    }

## Reading the result
- True values: slope 0.6, noise sd 1.2, so `true_delta90` is 3.62 points.
- With only 10 anchors the estimates are slope 0.65 and noise sd 1.02, giving `delta` 2.86. That is 21% too small. A resolution estimated from 10 anchors is itself uncertain, and here it is optimistic.
- The pool check agrees with the model: for gaps of 0 to 1 points, 57.8% of pairs are ordered correctly (model 57.0%); 2 to 3 points, 82.1% (81.2%); 3 to 4 points, 89.3% (89.2%); 4 to 6 points, 96.6%; beyond 8 points, 99.9%.
- So at this noise level a 1-point difference between candidates is close to a coin flip (about 58%), and a gap needs to be about 3.6 points before the proxy is right 90% of the time.

## Use it on your own predictions
    from tool import estimate_from_anchors, resolution, model_concordance, concordance_by_gap
    est = estimate_from_anchors(real_scores, proxy_scores, p=0.9)   # dict: slope, noise_sd, delta
    model_concordance(gap, slope, noise_sd)                         # P(correct order) for a given real gap
    concordance_by_gap(real, proxy, edges=[0, 1, 2, 3, 4, 6, 8, 12])  # empirical check on any set of files
Use `concordance_by_gap` directly on your anchors if you have 20 or more; with fewer, use the model.

## Limits
- Assumes constant, Gaussian, independent mismatch. In practice the mismatch is shared between files built similarly, so closely related candidates may be ordered better than the model says, and unrelated families worse.
- Assumes the proxy is linear in the real score; near a ceiling the effective slope drops (see item 007).
- The estimate of `s` from a few anchors is itself noisy; the demo shows a 21% error from 10 anchors.
- A resolution applies to the proxy's ordering of two files, not to the sampling noise of the board.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
