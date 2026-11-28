# Methods Kit 137 — Shared latent-shift counterfactuals and when they fail

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Latent vector arithmetic predicts a perturbation's effect in a cell type where it was never measured: learn a latent space, take the average latent shift between perturbed and control cells of the measured types, add it to the new type's control cells and decode. This item implements the idea with a linear (PCA) encoder so that every step is exact, and runs it on synthetic data built to show the two ways it fails: type-specific responses and responses outside the learned latent space.

**Background:** latent-space vector arithmetic for perturbation response, as introduced by scGen (Lotfollahi, Wolf & Theis, Nature Methods 2019), which uses a variational autoencoder. This is a minimal NumPy version with a PCA encoder, not scGen.

## Where it helps
Predicting a drug, signalling or knockout response for a cell type, donor, species or developmental stage where only controls were measured; building a baseline before training a deep generative model of perturbations; deciding whether a shared response is a reasonable assumption for your system. The leave-one-type-out loop is a template for testing any transfer method across cell types or embryos.

## How it works
With encoder z = P (x - m) and decoder x = m + P^T z (P holds the top k principal directions):

    dz = mean z(perturbed, training types) - mean z(control, training types)
    x_hat = decode(encode(x_control_new) + dz)

For a linear encoder the predicted change is exactly P^T P times the average gene-level shift: latent arithmetic is the gene-space shift projected onto the latent space. With k equal to the number of genes the two are identical. So a linear latent space only helps by removing noise outside its span, and the claims made for latent arithmetic rest on two assumptions that hold for any encoder:

1. The response is shared. The prediction is an average over training types, so the part of the response that differs between types is lost; the error grows with the type-specific component.
2. The response lies in the latent space. If the space is learned from control cells only, a response along directions that controls never vary in is projected to zero.

The data have 4 cell types, 60 genes and a 6-dimensional cell-state space. The response of type t is shared + gamma * specific_t, each part of norm 2 times its weight. Each type is held out in turn; the error is ||predicted perturbed mean - true perturbed mean|| / ||true change||, so predicting no change scores 1.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/137-latent-shift-counterfactuals/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "137-latent-shift-counterfactuals",
      "seed": 7,
      "setting": "4 cell types, 60 genes, 150 control + 150 perturbed cells per type, PCA latent k=8, leave one type out",
      "scenarios": [
        {
          "scenario": "shared response",
          "type_specific_gamma": 0.0,
          "latent_fit_on": "all",
          "relative_error": {
            "latent_shift": 0.1,
            "gene_space_shift": 0.104,
            "no_change": 1.0
          }
        },
        {
          "scenario": "half type-specific",
          "type_specific_gamma": 0.5,
          "latent_fit_on": "all",
          "relative_error": {
            "latent_shift": 0.359,
            "gene_space_shift": 0.36,
            "no_change": 1.0
          }
        },
        {
          "scenario": "mostly type-specific",
          "type_specific_gamma": 1.5,
          "latent_fit_on": "all",
          "relative_error": {
            "latent_shift": 0.639,
            "gene_space_shift": 0.639,
            "no_change": 1.0
          }
        },
        {
          "scenario": "new response directions, latent from all cells",
          "type_specific_gamma": 0.0,
          "latent_fit_on": "all",
          "relative_error": {
            "latent_shift": 0.112,
            "gene_space_shift": 0.104,
            "no_change": 1.0
          }
        },
        {
          "scenario": "new response directions, latent from controls only",
          "type_specific_gamma": 0.0,
          "latent_fit_on": "controls",
          "relative_error": {
            "latent_shift": 0.987,
            "gene_space_shift": 0.104,
            "no_change": 1.0
          }
        }
      ]
    }

## Reading the result
With a shared response the latent shift recovers the held-out type's response to a relative error of 0.1, about the same as adding the average gene-level shift (0.104). As the response becomes type-specific the error rises to 0.359 (gamma 0.5) and 0.639 (gamma 1.5), identically for both methods: no amount of latent arithmetic recovers what differs between types. When the response uses genes that do not vary among controls, a latent space learned from all cells still works (0.112), but one learned from controls only gives 0.987, almost the same as predicting no change, while the plain gene-space shift stays at 0.104.

## Use it in your own project
    from tool import fit_pca, latent_shift_predict, gene_space_shift_predict, leave_one_type_out
    pca = fit_pca(training_cells, k)                       # cells x genes, e.g. log-normalised
    pred = latent_shift_predict(ctrl_new, ctrl_train, pert_train, pca)
    leave_one_type_out(ctrl_list, pert_list, true_change, k=8)   # lists of per-type arrays

Always report the gene-space shift and the no-change baseline next to any latent method; if a non-linear model does not beat the gene-space shift in leave-one-type-out tests, its latent space adds nothing. Fit the latent space on data that include perturbed cells. For a non-linear version use scGen or CPA (scvi-tools ecosystem, Python).

## Limits
PCA is linear, so this item cannot show what a non-linear decoder gains, for example when a response depends on baseline expression (genes at zero cannot go down). The synthetic types differ only in their mean; real types also differ in which genes are expressed at all. The error is on the population mean, not on the shape of the perturbed distribution.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
