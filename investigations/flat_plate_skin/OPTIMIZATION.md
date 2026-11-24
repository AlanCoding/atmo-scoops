# Constrained optimization with dynamic exterior shear

This changes the skin model from fixed Cf=0.002 to the [finite-plate laminar reference-enthalpy estimate](../../modeling/aerodynamics/FLAT_PLATE_SHEAR.md). Wall temperature remains a 600 K capability assumption. All five rack **mass fractions** remain fixed. No published design is replaced.

The optimizer still controls total rack mass, perigee, initial reserve gas mass, initial reserve temperature and receiver target pressure. It uses the same widened bounds and fixed component capacities as the preceding experiment. Geometry and thrust-related hardware consequences remain derived. Every candidate gets one forward cycle; no hidden periodic shooting is added.

Solver termination: **Optimization terminated successfully**. Success: **True**. Iterations: **1**; evaluated configurations: **9**.

The laminar/edge-state/chemistry/curvature assumptions are unchanged from the shear screen. Numerical convergence does not validate those assumptions. An altitude-bound hit remains a search-domain limitation, not a material survivability prediction.

## Numerical path

Selecting dynamic shear at the previous design inputs first gave **282.029262 diagnostic days**, but ended with **38.147173 kg** excess reserve gas. That unclosed cycle is not a payoff result.
The direct warm start was deliberately stopped after **33 completed configurations**. Its late trials passed the original physical constraints but repeatedly missed the extra optimizer reserve guard by grams at nearly unchanged payoff. It is retained as **not converged**; no completed forward integration failed.
One explicit Newton correction using the measured closure Jacobian then adjusted only initial reserve mass, initial reserve temperature and receiver target. A fresh single-cycle integration verified the new seed. This is an outer initialization step, not an inner repeated-cycle solution for each design.
The verified seed has payoff **279.043873 days**, summed reserve mass residual **-0.000019892 kg**, reserve energy residual **0.000159407 MJ**, and fill residual **21.999609 Pa**. The restart again frees all five variables; its iteration/configuration counts above exclude the earlier attempt and this seed verification.
All original physical and extra guarded tolerances remain unchanged. Numerical sensitivity near an active closure band remains a workflow limitation even when the final restart converges.

- [Direct-start termination](../../results/transient/reduced_optimization/dynamic_skin/termination.json).
- [Explicit seed correction](../../results/transient/reduced_optimization/dynamic_skin_closed/seed_restoration.json).

## Selected quantities

| Quantity | Prior constant Cf | Dynamic shear |
|---|---:|---:|
| Total rack mass, t | 448.34172 | 448.07450 |
| Perigee, km | 85.09807 | 85.09807 |
| Initial reserve, kg | 4065.85052 | 4158.27422 |
| Initial reserve temperature, K | 350.15537 | 350.26740 |
| Receiver target, kPa | 5.63744 | 5.71875 |

Artificial bound hits: **perigee_delta_km**.

| Coordinate | Lower bound | Selected | Upper bound |
|---|---:|---:|---:|
| total_rack_mass_ratio | 0.25000000 | 0.87884233 | 1.50000000 |
| perigee_delta_km | -0.50000000 | -0.50000000 | 0.50000000 |
| reserve_delta_1000kg | -1.50000000 | 0.43840687 | 2.00000000 |
| reserve_temperature_delta_100K | -0.15000000 | 0.09940753 | 0.15000000 |
| receiver_pressure_ratio | 0.95238095 | 1.14256670 | 1.14285714 |

Receiver target remains only **1.453703 Pa** below its artificial upper search limit. Being formally inside that bound does not establish an unconstrained pressure optimum.

## Independent tighter replay

| Quantity | Prior constant Cf | Dynamic shear |
|---|---:|---:|
| Operating-orbit payoff, days | 286.782516 | 279.043707 |
| Dry mass, t | 13577.136410 | 13514.160409 |
| Net liquid, kg/orbit | 3485.931383 | 3565.990330 |
| Minimum total reserve gas, kg | 2431.939830 | 2552.893712 |

Capture **99.975593%**. Replay feasible: **True**. Failed original constraints: `{}`.
Payoff shift from the search integration: **+0.00003627 days**.
Reserve species closure residuals: **[-0.009034, -0.002776, -0.000156] kg**; reserve energy **0.022417 MJ**; receiver fill **22.122151 Pa**.

These are operating-orbit payoffs; export/circularization has not been added.

## Calculated shear

Impulse-weighted Cf **0.00092929**; skin impulse **1.142176 MN s**; skin/incident-mouth impulse **2.075181%**.
Near peak dynamic pressure: **225.787 Pa**, length-based Reynolds number **1.40981e+06**, reference temperature **5014.2 K**, and diameter-based Knudsen number **0.000297185**.
Fraction of modeled skin impulse in Kn_D>0.01 portions: **11.187%**. High-temperature and continuum extrapolation remain explicit limitations.

## Exact evidence

- [Manifest](../../results/transient/reduced_optimization/dynamic_skin_closed/manifest.json).
- [Termination](../../results/transient/reduced_optimization/dynamic_skin_closed/termination.json).
- [Evaluation history](../../results/transient/reduced_optimization/dynamic_skin_closed/evaluations.json).
- [Selected configuration](../../results/transient/reduced_optimization/dynamic_skin_closed/selected_config.json).
- [Replay and conservation](../../results/transient/reduced_optimization/dynamic_skin_closed/replay_summary.json).

## Verification

The full suite passes 185 tests, including signed finite-difference seed restoration near a pressure bound. The generalized seed helper reproduces the earlier fixed-Cf correction. The audit passes eight cycle resolution/conservation cases and Kepler energy/angular-momentum checks. No spacecraft physics or constraint tolerance was changed during this optimization.
