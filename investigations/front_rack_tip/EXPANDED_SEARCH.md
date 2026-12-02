# Expanded searches with a conditional edge-temperature guard

This is the archived prescribed-deposition guard. The
[new convection/inertia calculation](../../modeling/metal_coolers/FIRST_ROW.md)
replaces its assumed heat fraction in the
[9 m constrained length investigation](../starship_length/README.md).

The guard now participates in the constrained search, with physical payoff and
the temperature preference reported separately. This completes the numerical
integration in issue #27. It does **not** establish a reusable inlet heat flux,
service temperature or v1.0.2 release. The [reacting-inlet investigation](../reacting_inlet/README.md)
explains why that boundary remains an engineering uncertainty.

## Applying the same policy to the expanded designs

All three inputs are previously verified, closed cycles with tighter replays.
The solid model redistributes part of their saved heat toward the first edge;
it does not add that heat a second time. The imposed edge flux is a declared
fraction of incident kinetic-energy flux, capped by heat actually absorbed in
each interval. This is a sensitivity boundary, not a shock-heating correlation.
The provisional policy begins penalizing at 900 K and rejects 1000 K.

| Saved design | Physical operating payoff, days | Edge margin below 1000 K, 10% scenario | Penalized score, days |
|---|---:|---:|---:|
| Pressure-sized, 2000 km apogee | 278.56 | 11.57 K | 336.92 |
| L/D 10.4, derived reserve | 277.71 | 5.76 K | 545.13 |
| 1900 km apogee | 276.88 | 16.47 K | 302.59 |

These screening values use 256 axial cells and 1 s steps. At 3% deposition all
three incur zero penalty; at 30% all three fail the thermal gate. Thus the
unresolved boundary can reverse the preference for a longer, deeper-diving
craft. None of these scenarios proves an allowable perigee.

## A constrained search with the guard active

The pressure family retains diameter, stage mass fractions, thickness, gaps,
compressor topology, nominal pressure allocation and apogee. Its four scalar
coordinates are collected-batch ratio, total rack-mass ratio, initial reserve
mass offset and initial reserve temperature offset. Batch determines perigee
through the atmospheric-column inversion; actual capture and all periodic
conditions still require a full forward cycle.

For the explicitly imposed 10% boundary, the final SLSQP result is:

- **278.86457 days physical payoff**, versus **292.65681 score-days** including
  the **13.79224-day synthetic preference**; these are different quantities.
- **978.79 K edge peak**, versus **856.15 K blended front-rack peak** at the
  search resolution of 512 cells and 0.5 s.
- Solver success, two iterations and two full-cycle values in the final run;
  one was an exact-input cached cycle. No state was reset or iterated to closure.
- The **upper local total-rack bound is active**. This is a bounded local
  result, not a global or hardware-qualified optimum.

Exact inputs, local bounds, residuals, conservative heat accounting and the
separate physical/thermal feasibility flags are in
[`refreshed/termination.json`](../../results/transient/expanded_guard/refreshed/termination.json).
The [independent replay and three thermal grids](../../results/transient/expanded_guard/refreshed/validation.json)
are the acceptance record. The physical payoff differs by only 0.000053 day
on the tighter cycle integration. The saved receiver-fill, reserve species,
reserve energy, power, material and capture constraints retain their original
physical tolerances.

## Numerical disposition

The affine feasible-start problem is now solved as a linear program, using
HiGHS dual simplex. Applying nonlinear SLSQP to that linear problem had produced
a line-search failure under the steep thermal score. Regression tests check the
actual feasible polytope and invariance to positive objective scaling.

Nonlinear SLSQP still evaluates full transient physics. Coordinates are scaled
to the local box, while the objective stays in days. SLSQP uses one `ftol` for
multiple stopping tests: normalizing the objective and compensating `ftol`
also inadvertently tightened its constraint stopping tests. That normalization
is removed. The final thermal search declares a **0.1 score-day stopping
tolerance**, appropriate to its discretized synthetic preference; physical
acceptance thresholds are unchanged. For the original near-limit pressure
case, doubling 512 cells/0.5 s changes edge temperature only 0.0225 K but changes
the steep score by 0.2545 day. Chasing millidays in that score was unjustified.

The failed stale-map and over-scaled searches remain in the result folders.
All their forward cycles completed; a search-budget stop is not a failed ODE
integration or a physical rejection. Four fresh local derivatives supplied the
successful run. Maps propose steps and never certify the final design.

## Reproduction

Run from the repository root with the local environment:

```sh
.venv/bin/python -m investigations.front_rack_tip.run_expanded
.venv/bin/python -m investigations.coupled_sizing.local --folder results/transient/expanded_guard/refreshed --max-evaluations 5 --guarded-closure --scaled-coordinates --ftol-days 0.1
.venv/bin/python -m investigations.coupled_sizing.evaluate --family results/transient/expanded_guard/refreshed/family.json --x '[1.015583982801922,1.035,-0.03500971676567378,-0.009213291783840987]' --output results/transient/expanded_guard/refreshed --name replay_summary --tight
.venv/bin/python -m investigations.front_rack_tip.checkpoint
```

Existing physical caches require an exact physical-source fingerprint. The
guard has a separate code/boundary/policy signature and is recomputed when that
signature changes. The published v1.0.1 source, results and artwork are untouched.
