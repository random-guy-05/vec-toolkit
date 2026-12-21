# Methods Kit 154 — Transcription-factor activity by regression on a prior network

**Area** Gene networks · **Kind** build · **Dependencies** NumPy

Infer latent activity from normalized expression and a supplied signed target matrix. This example uses a ridge fit to handle overlap between regulator footprints.

**Background** Hoerl & Kennard, Technometrics, 1970, introduced ridge regression. Garcia-Alonso et al., Genome Research, 2019, benchmarked activity inference using regulons.

## Where it helps

Compare relative activity across annotated sample groups when curated regulator-target lists already exist. The activity can differ from expression of the regulator itself.

## How it works

Treat the genes of each expression profile as observations and the signed target columns as explanatory variables. The activity estimate solves (WᵀW + λI)a = Wᵀy for each sample.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/154-transcription-factor-activity-prior-regression/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "activity_correlation_with_planted_values": [
        0.9931,
        0.9933,
        0.9925
      ],
      "rmse": 0.1103
    }

</details>

## Reading the result

The inferred activities track the planted values even though several target genes are shared. The penalty controls instability when prior columns are similar.

## Use it in your own project

`activity(expression, prior, penalty=0.1)` takes (samples, genes) centred observations and a (genes, regulators) signed prior. Use decoupler for curated resources and scalable inference.

## Limits

The prior can be incomplete, context-dependent or wrong. Scale definitions and regularization affect activity amplitudes. Treat output as associations derived from the provided footprints.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
