# Methods Kit 163 — Turing patterns from an activator–inhibitor system in 2D

**Area:** Developmental models · **Kind:** teach · **Runtime:** ~2 s · **Dependencies:** NumPy

Two interacting species that are stable on their own can form spots or stripes once they diffuse at different rates. This item does the linear-stability analysis of a two-species reaction–diffusion system (conditions, unstable band, fastest-growing wavelength) and then simulates it on a periodic 2D grid to see how the prediction compares with the pattern that actually forms.

**Background:** Turing, Philosophical Transactions of the Royal Society B, 1952 (the chemical basis of morphogenesis); activator–inhibitor formulation by Gierer and Meinhardt, Kybernetik, 1972. The reaction terms are the Schnakenberg kinetics (Schnakenberg, Journal of Theoretical Biology, 1979), a common textbook example. This is a minimal NumPy implementation of the idea, not of any published code.

## Where it helps
Reasoning about periodic patterns in development (digits, feather and hair follicle spacing, palatal ridges, skin stripes) before fitting anything: which diffusion ratio is needed, what wavelength to expect from reaction and diffusion rates, and how pattern size changes with tissue size. It is also a check on any reaction–diffusion simulation you write: the unstable band from the dispersion relation must match what the code grows.

## How it works
- Kinetics: `u_t = Du ∇²u + a − u + u²v`, `v_t = Dv ∇²v + b − u²v`. Steady state `u0 = a + b`, `v0 = b/(a + b)²`. `J` is the kinetic Jacobian there.
- A perturbation `exp(ik·x + σt)` grows at the largest real part `σ(k²)` of the eigenvalues of `J − k² diag(Du, Dv)`.
- Diffusion-driven instability needs: `tr J < 0`, `det J > 0` (stable without diffusion), `Dv J11 + Du J22 > 0`, and `(Dv J11 + Du J22)² > 4 Du Dv det J`. The last two give a critical `Dv/Du` (about 8.57 here).
- The unstable band is between the roots of `Du Dv k⁴ − (Dv J11 + Du J22) k² + det J = 0`; the fastest-growing `k` sets the predicted wavelength `2π/k`.
- Numerics: semi-implicit (IMEX) Euler with a Fourier-space diffusion step, `u^ = (u^ + dt N^)/(1 + dt D k²)`. Diffusion is implicit, so there is no diffusive CFL limit; the reaction terms are explicit and have rates of order 1, so `dt = 0.05` is safe (the single-mode check uses `dt = 0.01`). Periodic boundaries, 64 × 64 grid.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/163-turing-activator-inhibitor-2d/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "163-turing-activator-inhibitor-2d",
      "seed": 7,
      "a": 0.1,
      "b": 0.9,
      "Du": 1.0,
      "Dv": 20.0,
      "steady_state_u_v": [
        1.0,
        0.9
      ],
      "jacobian": [
        [
          0.8,
          1.0
        ],
        [
          -1.8,
          -1.0
        ]
      ],
      "eigenvalues_without_diffusion_real_parts": [
        -0.1,
        -0.1
      ],
      "turing_conditions": {
        "stable_without_diffusion": true,
        "activator_self_enhancing": true,
        "diffusion_condition_dv_j11_plus_du_j22_positive": true,
        "discriminant_positive": true,
        "all": true
      },
      "critical_Dv_over_Du": 8.568,
      "unstable_band_k": [
        0.272,
        0.8222
      ],
      "fastest_growing_k": 0.4866,
      "fastest_growing_wavelength": 12.911,
      "max_growth_rate": 0.2632,
      "simulation": {
        "L": 40.0,
        "grid": 64,
        "dt": 0.05,
        "t_end": 300.0,
        "u_min": 0.277,
        "u_max": 3.027,
        "u_std_over_mean": 0.763,
        "dominant_k": 0.6283,
        "wavelength": 10.0,
        "wavelength_ratio_simulated_to_linear": 0.775
      },
      "no_pattern_when_Dv_too_small": {
        "Dv": 4.0,
        "turing_conditions_all": false,
        "u_std_over_mean": 0.0
      }
    }

</details>

## Reading the result
With a = 0.1, b = 0.9 the steady state is (1, 0.9) and without diffusion both eigenvalues have real part −0.1: stable. All four Turing conditions hold at Dv/Du = 20, above the critical ratio 8.568. The unstable band is k = 0.272 to 0.822 and the fastest-growing mode is k = 0.4866, a wavelength of 12.9 with growth rate 0.263. After 300 time units the simulation has formed a strong pattern (activator between 0.277 and 3.027, relative standard deviation 0.763) whose dominant wave number is 0.628, a wavelength of 10.0, inside the predicted band. The linear prediction therefore gives the right scale and the right band but not the exact final wavelength: the ratio of simulated to predicted wavelength is 0.775. Nonlinear terms and the discrete set of wave numbers allowed by the periodic box (multiples of 2π/40 = 0.157) pick the final one. With Dv = 4, below the threshold, the small initial noise decays away and the standard deviation is zero to the printed precision.

## Use it in your own project
- `jacobian`, `growth_rate`, `turing_conditions`, `unstable_band`: swap in the Jacobian of your own kinetics (any 2 × 2, or generalise `growth_rate` to n species) to get the band before simulating.
- `simulate(a, b, Du, Dv, L, n, t_end, dt, rng, noise, init)` returns `(u, v)` on an `n × n` grid. Replace `f` and `g` inside the loop for other kinetics; keep diffusion in Fourier space for periodic boxes.
- `dominant_wave_number(field, L)` gives the pattern scale from the radially binned spectrum.
- For no-flux boundaries, anisotropic or growing domains, or curved surfaces, move to a finite-element or finite-volume PDE package.

## Limits
Toy model: abstract kinetics with no identified molecules, a periodic domain, no growth, and one parameter set. Real patterns depend on boundary conditions, domain growth and noise, and many different networks give Turing-type instabilities. The linear band predicts when a pattern starts, not its final wavelength or shape (spots versus stripes).

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
