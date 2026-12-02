# Nine-metre craft: constrained length and first-row cooling

This is a preliminary next-version calculation, not a replacement for the
published v1.0.1. It retains deployable SiC followed by aluminum coolers. Fixed
ammonia-cooled metal, additional hardware layout and lifetime qualification are
outside this study. See [numerical results](RESULTS.md).

The new [first-row diagnostic](../../modeling/metal_coolers/FIRST_ROW.md) integrates
finite convective heat transfer and SiC thermal inertia. It uses the actual first
physical row, the admitted gas history and equilibrium stagnation enthalpy.
There is no imposed fraction of incident energy. Its temperature is an additional
acceptance condition and preference penalty, with no feedback or second heat
debit in the original simulation.

## Five coordinates

| Independent coordinate | What changes with it |
|---|---|
| L/D | Length at fixed 9 m diameter, available receiver volume, hull and side friction |
| Atmospheric batch ratio | Perigee obtained by inverting the integrated atmospheric column; extensive equipment scaled with throughput |
| Total rack inventory multiplier | All five rack masses and physical depths, preserving stage mass fractions, thickness and gaps |
| Initial reserve mass multiplier | Valve-only reserve starting inventory; must be replenished over the cycle |
| Initial reserve temperature | Reserve starting energy; must close over the cycle |

The last two are periodic-state coordinates, not free stored propellant or energy.
The receiver's final pressure is calculated. The nominal pressure target and
component capability assumptions remain fixed; receiver fill and reserve mass/
energy are three equality constraints. All original path/closure constraints
remain, including at least 99.9% admission, no missing thrust, recovery of racks,
electrical and thermal storage, packaging, material, pressure and conservation.

The physical objective is dry mass divided by new useful liquid per cycle,
multiplied by orbital period. This is an **operating-orbit** payoff; it excludes
product export/circularization. The existing synthetic temperature preference
starts at 900 K, diverges approaching the provisional 1000 K cap, and is reported
separately from physical payoff days. The cap is a conservative study input, not
a sourced SiC melting temperature or a lifetime certification.

## Grouped sizing and fixed assumptions

The source is `../diameter_length/d9_ld15_startup.inputs.json`. Diameter is 9 m,
apogee 2000 km. Isp, finite burn duration, stage pressure ratings and compressor
capabilities, rack materials, plate thickness/gaps/offset rows, initial rack
temperatures and deployment speed retain that source. Side friction uses its
implemented finite-flat-plate model. Solar travel includes the revised
`2 sqrt(area)` distance and delayed collection onset.

The first compressor's volumetric suction and startup-corrected motor are held
fixed; at fixed mouth area denser intake does not require proportional suction
volume. Later compressor displacement/motors, coast equipment, reserve gas
volume and the extensive capacities listed in `run.py` scale with atmospheric
batch. Actual transient throughput is still calculated, not forced. Incomplete
admission disqualifies a design.

For a feasible numerical starting family, the scaled source has warm-store mass
multiplied by 2, radiator area by 1.3, battery energy by 1.2 and solar area by 1.15.
These are explicit conservative capacity allowances, **not independently
optimized subsystem sizes**. First-row temperature motivates a starting rack
multiplier of 4. Their cost is included. A future broader search can remove
unneeded margins; this local result is not the minimum achievable 9 m craft mass.

The initial equipment bay is sized for 80% utilization. Its allocation per unit
batch is then frozen in `family.json`: small package changes use annular headroom
instead of silently shrinking the receiver. Required package volume, available
gas volume and actual utilization are checked for every candidate. The initial
worksheet matches main-receiver gas volume and incident batch ratios, then the
outer restoration solves the actual cycle pressure and reserve residuals.

## Numerical procedure

1. Build hardware and a capacity-scaled seed, without simulating repeated cycles.
2. Measure five independent full-cycle perturbations.
3. Restore three cycle equalities with bounded outer Newton/Broyden corrections.
4. Re-measure the five local derivatives at the feasible point.
5. Run SLSQP on actual full-cycle objective and constraint values. A measured
   local response matrix supplies derivatives, and the temperature penalty uses
   its analytic derivative. A monotone curve through completed thermal trials
   improves its local temperature derivative and proposes a starting point.
   No surrogate-only acceptance is allowed.
6. Replay the selected physical inputs at tighter cycle and row time resolution.

Each candidate is one forward integration. The first-row calculation adds one
independent scalar thermal integration. A candidate is capped at 300 seconds and
250,000 primary RHS evaluations; the initial optimization budget is 12 new
cycles, 10 SLSQP iterations. Bounds, local matrix and solver termination are
saved. A successful local solver exit is not a global optimum or a validation
of the inlet/transport correlations.

The first six complete search trials demonstrated the rack/temperature trade,
but took repeated large steps into the steep thermal penalty. They are retained
as `coarse_opt*.json`. A cheap five-coordinate constrained proposal using those
measured temperatures initializes the final full-cycle search. The objective is
scaled by 10 days for numerical conditioning; the termination tolerance remains
0.02 score-days. This changes neither the physical objective nor its minimizer.
The curve/proposal is explicit in `proposal.json`. Final acceptance and replay
always use a newly integrated cycle and the convective thermal diagnostic.

The initial response matrix at rack multiplier 4 was too stale near the hotter
3.39 candidate: actual cycle merits disagreed with predicted directional changes.
The three `stale_opt*.json` trials remain physically feasible, but that search
was interrupted rather than labeled converged. The final search remeasures all
five derivatives at `near_solution.json`, using one-tenth the earlier probe
steps. This is a local model refresh, not new physics or relaxed closure.

An initial unshifted empty-liquid inequality exposed a numerical issue: an
approximately -1e-19 kg value with similarly tiny derivatives could dictate
SLSQP's search direction. `values()` now includes the cycle's existing 1e-6 kg
roundoff allowance in that inequality. This does not change the simulated
inventory or relax the cycle acceptance criterion. A linearized reproducer and
regression tests cover both improvement of the measured local problem and
rejection of a real negative inventory. The interrupted trial is retained as
`unshifted_opt00.json`; it is not an accepted design or an integration failure.

L/D initially remains in the existing 8–15 implementation domain; the local
search spans 14–15. Its upper boundary is a numerical study scope, not a physical
maximum length. A preference for that boundary is reported as such.

## Reproduction and evidence

Run commands from the repository root using the local venv:

```sh
.venv/bin/python -m investigations.starship_length.run seed
.venv/bin/python -m investigations.starship_length.probes 0
# Repeat probe indices 1 through 4.
.venv/bin/python -m investigations.starship_length.restore
.venv/bin/python -m investigations.starship_length.restore --from-name restored --name restored2
.venv/bin/python -m investigations.starship_length.probes 0 --base near_solution --prefix precise --step-scale .1
# Repeat precise probe indices 1 through 4.
.venv/bin/python -m investigations.starship_length.optimize
.venv/bin/python -m investigations.starship_length.report
.venv/bin/python -m investigations.starship_length.window_check
```

Saved compact results contain exact inputs and the physical-package fingerprint.
Matching evidence is reused; mismatching inputs/equations are rejected. To force
an independent replay, use a new `--name` with `run evaluate --x '[...]' --tight`.
The final search uses the saved six coarse thermal trials. The tighter replay
also refines stored gas/flow histories from 401 to 1601 samples, in addition to
halving the maximum main-integrator step and independent thermal step.
Full trajectories are regenerable local artifacts under
`.local-artifacts/starship_length/`, excluded from Git. The compact inputs,
residuals, measured derivatives and solver status are the tracked evidence.

The thermal constraint does not mathematically guarantee a finite optimum in
altitude. Increasing rack inventory with incoming mass can preserve absorbed
energy per kilogram of SiC. The model must be allowed to demonstrate that
direction rather than inventing a material limit to force a preferred length.
