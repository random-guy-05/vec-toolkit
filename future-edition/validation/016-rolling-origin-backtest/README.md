# Toolkit 016 — A rolling-origin backtest for extrapolation: the origins you test on decide the winner

**Area:** Local validation and score prediction · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

Extrapolating past the last observed stage can be backtested by pretending an earlier stage was the last and forecasting the next one or two. If expression programmes accelerate early and saturate late, early origins reward trend-following and late origins reward copying or damping. This item shows how the choice of origins decides which method looks best.

## Why it matters for the next edition
Extrapolation tasks ask for a stage after the last training stage, where programmes may already be switching off or saturating. A backtest averaged over all origins is dominated by the early, fast-changing part of the series and can favour a method that is the worst at the target.

## What the tool does
- Methods (`forecast`): `copy` (last stage), `linear` (last + h * last slope), `damped` (last + slope * sum of phi^k for k = 1..h, phi = 0.5).
- `rolling_origin(data, origins, h)`: for each origin `o`, use only stages up to `o` to forecast `o + h` and report mean RMSE per method. A test confirms that stages after the evaluation stage are never used.
- Data: 100 logistic programmes that switch on between stages 3.5 and 7.5, observed at stages 0 to 9 with noise; the unseen target is stage 9 + h. Origin windows: early (2 to 4), late (the last three origins that leave room for horizon h), all. 40 repetitions, horizons 1 and 2.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/016-rolling-origin-backtest/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "observed_stages": "0..9",
      "damped_phi": 0.5,
      "rows": [
        {
          "horizon": 1,
          "evaluated_on": "early_origins",
          "rmse_copy": 0.3793,
          "rmse_linear": 0.246,
          "rmse_damped": 0.2907,
          "best": "linear"
        },
        {
          "horizon": 1,
          "evaluated_on": "late_origins",
          "rmse_copy": 0.3782,
          "rmse_linear": 0.259,
          "rmse_damped": 0.2263,
          "best": "damped"
        },
        {
          "horizon": 1,
          "evaluated_on": "all_origins",
          "rmse_copy": 0.3688,
          "rmse_linear": 0.2492,
          "rmse_damped": 0.2571,
          "best": "linear"
        },
        {
          "horizon": 1,
          "evaluated_on": "unseen_target",
          "rmse_copy": 0.1383,
          "rmse_linear": 0.2133,
          "rmse_damped": 0.1294,
          "best": "damped"
        },
        {
          "horizon": 2,
          "evaluated_on": "early_origins",
          "rmse_copy": 0.8118,
          "rmse_linear": 0.5272,
          "rmse_damped": 0.6683,
          "best": "linear"
        },
        {
          "horizon": 2,
          "evaluated_on": "late_origins",
          "rmse_copy": 0.8114,
          "rmse_linear": 0.5685,
          "rmse_damped": 0.5373,
          "best": "damped"
        },
        {
          "horizon": 2,
          "evaluated_on": "all_origins",
          "rmse_copy": 0.7467,
          "rmse_linear": 0.5242,
          "rmse_damped": 0.5662,
          "best": "linear"
        },
        {
          "horizon": 2,
          "evaluated_on": "unseen_target",
          "rmse_copy": 0.1829,
          "rmse_linear": 0.4099,
          "rmse_damped": 0.1596,
          "best": "damped"
        }
      ]
    }

## Reading the result
- Horizon 1: early origins and all origins pick linear (RMSE 0.246 and 0.249, against copy 0.379 and 0.369). Late origins pick damped (0.226, against linear 0.259 and copy 0.378). On the unseen target, damped (0.129) and copy (0.138) beat linear (0.213).
- Horizon 2: the same pattern. All-origin backtest: linear 0.524, damped 0.566, copy 0.747. Target: damped 0.160, copy 0.183, linear 0.410. The backtest over all origins picks the method that is worst of the three at the target here, with 2.6 times its error.
- Late origins pick damped at both horizons, which is also the best method on the target. The margin over copy is small (0.129 against 0.138 at horizon 1).
- Backtest errors (0.23 to 0.81) are larger than target errors (0.13 to 0.41), partly because the backtest is scored against noisy observations and partly because the target stages have settled.

## Use it on your own predictions
    from tool import forecast, rolling_origin
    # data: (stages, genes) array of per-stage profiles in stage order
    err = rolling_origin(data, origins=range(len(data) - 4, len(data) - 1), h=1)   # dict method -> mean RMSE
    pred = forecast(data, h=1, method="damped", phi=0.5)                           # forecast stage len(data)-1+h
Use origins as close as possible to the position of the real target. Report the error per origin window, as the table does, not one average.

## Limits
- Which late origin is "late" depends on where the series saturates; the demo's windows are chosen for logistic switches at stages 3.5 to 7.5.
- Three simple methods and a damping factor fixed at 0.5. A tuned method may behave differently.
- In real series the target may not be saturating at all (a new programme may switch on after the last stage). Then early origins would be the better guide.
- The target error is in simulation only, against the noise-free truth.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
