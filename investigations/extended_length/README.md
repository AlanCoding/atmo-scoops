# Wider length search at 9 m diameter

This extends the [bulk-only SiC comparison](../row_thickness/RESULTS.md).
Diameter remains 9 m; the whole-bank SiC cap remains 1000 K and the aluminum
cap 550 K. The separate uniform-first-row constraint and synthetic temperature
penalty remain omitted. The only primary-package change is widening the input
validator's L/D study domain from 8–15 to 8–60. This is permission to investigate,
not a structural qualification of a 540 m spacecraft.

The same five coordinates vary: L/D, atmospheric batch scale, total rack scale
with fixed stage proportions, starting reserve inventory factor, and starting
reserve temperature. Perigee follows by inverting the incident atmospheric
column. Apogee remains 2000 km. The receiver-fill and reserve mass/energy
equalities remain, together with 99.9% admission, feed, material, packing,
thermal/electrical periodicity and conservation checks. Every candidate is one
forward cycle. There is no repeated-cycle solve hidden inside an evaluation.

## What can limit this family

The inherited first compressor has fixed suction and startup-corrected motor
capacity; later compressor and processing capacities scale with batch. Racks
scale with batch times the freely varied rack multiplier. Propulsion is resized
from actual capture plus skin impulse. The installed bay allowance scales with
batch; actual equipment must fit it. None of these grouped sizing rules is a
fully free subsystem optimization.

Each forward rack mechanism must also fit its existing one-metre hatch bay.
Its mass/volume is proportional to plate area, hence to batch times rack scale
for fixed thickness and pitch. The search includes this exact smooth packing
inequality before attempting hardware compilation. A packing-limited solution
must not be described as a skin-friction optimum. Increasing hatch allowance
would be a separate paid layout change, not free equipment volume.

The geometric seed matches receiver volume per incident kilogram. It is only
an initial proposal; the actual cycle must restore the pressure and reserve
inventories. A scalar root that lands on a hardware-domain discontinuity is
explicitly rejected as an unmatched seed. The diagnostic `seed30` was evaluated
before this additional seed check: its receiver does not fill and its low
arithmetic payoff is invalid. It is retained as rejected evidence, never as a
point on a feasible payoff curve.

## What the existing shear equation predicts

At approximately fixed speed and reference properties, the implemented laminar
finite-flat-plate law gives

```
F_skin ∝ D sqrt(rho L)
mass_capture_rate ∝ D² rho
skin_impulse / captured_mass ∝ sqrt(L/rho) / D
```

If adding usable length permits density to rise approximately in proportion
to length, this contribution per collected kilogram tends to a constant. If
fixed front equipment occupies a length L0, the simple storage scaling is
rho ∝ L−L0, giving a decreasing factor sqrt[L/(L−L0)]. Therefore this particular
shear law does not by itself guarantee a finite economic best length along a
density-matched family. At fixed altitude, in contrast, skin drag grows with
sqrt(L) without a corresponding supply increase.

That is a scaling argument, not a solved optimum. Atmospheric scale height,
thermal/capacity constraints and actual geometry still enter the cycle.
The [flat-plate model dossier](../../modeling/aerodynamics/FLAT_PLATE_SHEAR.md)
documents its laminar, frozen-gas, reference-enthalpy assumptions. Transition,
curvature, reacting flow and structural length penalties are not established
by this screen. The thickness proxy can exceed the vehicle radius, so a local
planar boundary layer is especially provisional here.

## Numerical method

`run.py` preserves exact inputs, mass/impulse ledgers and acceptance residuals in
compact JSON. Full trajectories go only to ignored `.local-artifacts/extended_length`.
`optimize.py` uses SLSQP with actual integrated objective/constraint values,
measured local derivatives and, where requested, a measured nonlinear rack
response. A proposal map guides the search but cannot certify feasibility.
Forward evaluations have 300 s / 250,000-RHS caps; one refinement has a
12-new-cycle budget. Tighter selected-point replay is separate.

The receiver equality uses pressure error times receiver volume; reserve mass
and energy errors are divided by batch scale. These are positive rescalings
of the same three zero conditions, not changes to physics or feasibility
tolerances. They reduce the changing pressure/volume and extensive-inventory
slopes across the wider family. A search using the original local slopes was
stopped after two exploratory trials; its residuals remain in `wide_00/01`.
The later proposal from an unrestored long-craft seed also failed before any
new cycle: independently linearized scaled equalities and unscaled closure
inequalities were inconsistent far from periodicity. That failed proposal is
preserved in `unrestored_proposal.json`. It is not a forward-integration failure
or a reported optimum. Explicit outer reserve/fill restoration supplies a
feasible start before final local optimization. Restored survey cases retain
their actual acceptance residuals; their four-cycle outer budget does not imply
that every equality is zero to arbitrary precision.

The final search expresses the existing material limit as five inequalities,
one for each bank, rather than differentiating the minimum margin over unlike
materials. Their minimum is exactly the original reported material margin:
the feasible set does not change. A measured rack-temperature curve corrects
only those five response derivatives; it does not replace the integrated
temperatures used for acceptance or alter pressure, energy or mass equations.
The preliminary aggregate-margin trial `final_00` overheated both front banks
and remains rejected. Separate limits avoid attributing the aluminum bank's
local temperature slope to the SiC bank after the active constraint switches.
The unbuffered refinement then alternated across the aluminum cap by about
0.0002 K. The final run starts from its feasible neighborhood and requires an
additional 0.1 K temperature margin. This is an inward numerical buffer, not
a relaxed material limit; the original full-cycle gate and tighter replay
remain mandatory. Both earlier searches are retained as development evidence,
not claimed as successfully terminated optimizations.

Physical payoff is dry mass divided by net new useful liquid per orbit, times
orbital period. It remains an operating-orbit metric; export/circularization
is not credited or solved here. The published v1.0.1 result is unchanged.

## Reproduction

From the repository root with its local venv:

```sh
# Compact exact inputs are retained for every completed physical trial.
.venv/bin/python -m investigations.extended_length.replay cycles/material_02.json --name start_replay --tight
# Recreate the five measured local perturbations; repeat indices 1–4.
.venv/bin/python -m investigations.extended_length.optimize probe --index 0 --base closed60_1 --prefix fresh60
.venv/bin/python -m investigations.extended_length.optimize optimize --base closed60_1 --prefix fresh60 --start material_02 --label guarded --temperature-buffer-K 0.1
.venv/bin/python -m investigations.extended_length.replay guarded_selected.json --name final_tight --tight
.venv/bin/python -m investigations.extended_length.report
```

Cached compact cycles are reused only with matching physical inputs and equation
fingerprints. A tight replay regenerates its ignored trajectory when absent.
Search reproduction reuses the saved measured responses; rerun an exact cycle
under a new `--name` to independently check it. The report rejects infeasible
selected/tight results or changed physical inputs.
