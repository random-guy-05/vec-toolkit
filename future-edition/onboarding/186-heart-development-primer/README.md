# Toolkit 186 — Heart development primer with a toy two-field lineage model

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

The mouse heart is built from two broad progenitor sources. First heart field (FHF) cells differentiate early and form much of the early heart tube and later the left ventricle. Second heart field (SHF) cells stay proliferative longer, outside the heart, and are added later at both poles, contributing to the outflow tract, right ventricle and parts of the atria. This item gives a short primer and a toy two-pool model that shows the consequence for prediction: the source mix of cardiomyocytes keeps changing with stage.

## Why it matters for the next edition
3D heart tasks ask for the cells of a developing heart at a stage. If the composition shifts over time (more SHF-derived cells, a changing progenitor share), copying a nearby stage gets the composition wrong. And because SHF progenitors sit outside the heart in pharyngeal mesoderm, whether they appear in the sample depends on how the heart region was dissected or cropped. Check the data documentation for that.

Rough timeline (approximate, varies between embryos): a cardiac crescent forms around E7.5, a linear heart tube around E8.0, looping begins around E8.5, and the chambers become distinct over roughly E9.5–E10.5.

## What the tool does
Per quarter-day step, each pool updates as

    P <- P (1 + g - d),   CM += d P   (P taken before the update)

with invented rates: FHF grows slowly and differentiates fast (g = 0.05, d = 0.40); SHF grows fast and differentiates slowly (g = 0.30, d = 0.15) and starts at E8.0. For the FHF the cumulative cardiomyocyte count has the closed form `CM_F(t) = d P0 (r^t - 1) / (r - 1)`, `r = 1 + g - d`, which the tests check against the simulation. `sample_cells` draws a multinomial sample of identities at one time point.

It also lists common markers with their caveats: Nkx2-5 (progenitors and cardiomyocytes of both fields), Tbx5 (biased to FHF-derived left ventricle and atria), Hcn4 (early FHF, later conduction system), Isl1 (enriched in SHF progenitors, also outside the heart), Tnnt2 (cardiomyocyte sarcomere), Myl7 (early, later atrial, myocardium), Nppa (chamber myocardium). None is perfectly specific; use combinations.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/186-heart-development-primer/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "parameters_toy": {
        "dt_days": 0.25,
        "start_day": 7.5,
        "steps": 12,
        "fhf_P0": 100.0,
        "fhf_growth": 0.05,
        "fhf_diff": 0.4,
        "shf_P0": 100.0,
        "shf_growth": 0.3,
        "shf_diff": 0.15,
        "shf_start_day": 8.0
      },
      "trajectory": [
        {
          "day": 7.5,
          "cardiomyocytes": 0.0,
          "shf_share_of_cm": 0.0,
          "progenitor_fraction": 1.0
        },
        {
          "day": 8.0,
          "cardiomyocytes": 66.0,
          "shf_share_of_cm": 0.0,
          "progenitor_fraction": 0.683
        },
        {
          "day": 8.5,
          "cardiomyocytes": 126.1,
          "shf_share_of_cm": 0.256,
          "progenitor_fraction": 0.543
        },
        {
          "day": 9.0,
          "cardiomyocytes": 180.6,
          "shf_share_of_cm": 0.415,
          "progenitor_fraction": 0.503
        },
        {
          "day": 9.5,
          "cardiomyocytes": 242.0,
          "shf_share_of_cm": 0.543,
          "progenitor_fraction": 0.492
        },
        {
          "day": 10.0,
          "cardiomyocytes": 318.6,
          "shf_share_of_cm": 0.646,
          "progenitor_fraction": 0.491
        },
        {
          "day": 10.5,
          "cardiomyocytes": 418.2,
          "shf_share_of_cm": 0.728,
          "progenitor_fraction": 0.492
        }
      ],
      "sampled_500_cells_first_and_last": [
        {
          "fhf_prog": 251,
          "shf_prog": 249,
          "cm_from_fhf": 0,
          "cm_from_shf": 0
        },
        {
          "fhf_prog": 0,
          "shf_prog": 237,
          "cm_from_fhf": 61,
          "cm_from_shf": 202
        }
      ],
      "markers_general": {
        "Nkx2-5": "cardiac progenitors and cardiomyocytes (both fields)",
        "Tbx5": "biased to FHF-derived left ventricle and atria",
        "Hcn4": "early FHF/cardiac crescent; later conduction-system cells",
        "Isl1": "enriched in SHF progenitors (also expressed outside the heart)",
        "Tnnt2": "cardiomyocyte sarcomere (troponin T)",
        "Myl7": "early/atrial myocardium",
        "Nppa": "chamber (working) myocardium"
      }
    }

## Reading the result
- At E8.0 all 66.0 cardiomyocytes come from the FHF (SHF share 0.0).
- The SHF share rises to 0.256 at E8.5, 0.543 at E9.5 and 0.728 at E10.5, while total cardiomyocytes grow from 126.1 to 418.2.
- The progenitor fraction falls from 1.0 to about 0.49 and then holds, because the SHF pool keeps growing faster than it differentiates.
- A 500-cell sample at the last time point has no FHF progenitors left (0), 237 SHF progenitors, 61 FHF-derived and 202 SHF-derived cardiomyocytes. The population at the end is not a scaled-up copy of the one at the start.

## Use it on your own predictions
    from tool import simulate, PARAMS
    rows = simulate(dict(PARAMS, shf_growth=0.2, shf_start_day=8.25))
Use the toy to reason about how sensitive a composition is to rates you are unsure of. On real data, track the fraction of cells in marker-defined groups across training stages before choosing between copying and extrapolating.

## Limits
- Rates, pool sizes and the start day are invented; only the qualitative pattern is meant.
- No space, no other heart cell types (endocardium, epicardium, neural-crest-derived cells, blood), no cell death, and the two fields are treated as cleanly separate, which they are not.
- The marker list is a starting point; check the literature for the stage and region you work on.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
