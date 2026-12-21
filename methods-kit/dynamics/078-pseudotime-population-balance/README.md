# Methods Kit 078 — Population balance on pseudotime with density, drift and birth–death

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example evolves a density along a synthetic developmental coordinate with prescribed drift and local growth or loss. It contrasts mass-conserving transport with changing population mass.

**Background:** Population-balance analysis for snapshot data, Weinreb et al., PNAS 2018. The numerical step is the conservative first-order finite-volume upwind method. This example implements the core ideas in NumPy.

## Where it helps

Compare how a state distribution could change under movement alone and under spatially varying birth and death along an observed trajectory.

## How it works

Use dρ/dt = -d(vρ)/dx + gρ. At each internal edge take flux from its upstream bin, set boundary fluxes to zero, and update each bin by flux divergence. Then multiply by 1 + dt g. Check the outgoing flux step size for nonnegative results.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/078-pseudotime-population-balance/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "initial_mass": 1.0,
      "transport_only_mass": 1.0,
      "mass_with_growth": 1.4954,
      "mean_position_initial": 0.2002,
      "mean_position_transport_only": 0.5502
    }

</details>

## Reading the result

Drift advances the centre of mass while conserving total density. Allowing positive net growth downstream raises total mass in this example.

## Use it in your own project

Call `advance_density(density, edge_velocity, net_growth, dx, dt)` with n bin densities, n-1 interior velocities and n net rates or one constant rate. FiPy offers higher-order finite-volume methods.

## Limits

Snapshot changes alone cannot uniquely determine drift or growth. The educational integrator uses no-flux boundaries and can smear sharp features through numerical diffusion.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
