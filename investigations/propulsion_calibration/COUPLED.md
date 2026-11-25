# Propulsion efficiency in a closed coupled-cycle sensitivity

Reducing the assumed **total thrust efficiency from 60% to 40%** increases the
verified development point's operating-orbit payoff from **355.88 to 460.73
days** after explicit power/thermal resizing and closure correction. Dry mass
rises from **17,538 to 22,988 tonnes**. Both the nominal and tighter 40% runs
satisfy the current cycle constraints. These are capability sensitivities, not
measured nitrogen–oxygen thruster performance or a new version release.

The reference is the [resized compressor-bank candidate](../compressor_map/RESIZED_CYCLE.md),
not the frozen 306.4-day publication model. Existing inlet, power-only rack-loss,
compressor-map, deployment and warm-store assumptions remain conditional. This
comparison does not combine the separate reacting-gas, fixed-store or explicit
cryogenic-circuit investigations into a new spacecraft.

## What changes and what remains independent

At fixed impulse `J` and exhaust speed `u`, propulsion mass flow depends on
`J/u`, while electrical energy depends on `J u/(2 eta)`. The first 40% replay,
at exactly the original orbit, consumes **3,482.774 kg**, equal to its source.
Lower efficiency is not a reason to invent additional propellant consumption.

Power-system sizing starts from the saved attribution of load to propulsion:

- Increase battery energy/power and solar area by their propulsion fractions
  times the electrical multiplier. Retain the collection shares.
- Resize the bus for the higher thrust power. Thruster mass follows the existing
  specific-mass capability at the new installed power.
- Resize warm thermal capacity and radiator area for retained thruster heat and
  additional electrical losses. The existing 20% retention of non-thrust power
  remains an independent, uncalibrated capability.
- Compile all changed package volumes. The receiver becomes smaller; an initial
  reserve preload and receiver-fill target scale by inverse receiver volume.

The bore, L/D, apogee, Isp, burn duration, rack masses/materials/geometries,
compressor capacities and processing hardware remain fixed. No reserve refill
compressor is introduced. Initial inventory and perigee are subsequently
corrected explicitly to restore the resized receiver/valve schedule.

The frozen [load-partition basis](coupled_basis.json) keeps this worksheet
reproducible without requiring an untracked 15 MB source trajectory. It retains
the source input, hardware, load attribution and exact source-history hash.
The basis reconstructs the original evaluated inputs exactly; it is not a new
physical coefficient fitted to the sensitivity result.

## The first run exposes physical residuals

The first resized run completes normally and captures **99.9801%** of the
incident supply. It nevertheless fails acceptance: the warm store peaks at
**455.02 K**, reserve mass ends **12.85 kg above** its starting value, and the
receiver peak is **101.08 Pa below** the algebraically predicted fill target.
Its 465.26-day quotient is retained only as an unclosed diagnostic.

Increasing warm-store mass by another 10% lowers its peak to 445.94 K. This is
an explicit capacity change, with mass and volume charged. It leaves reserve
closure and receiver matching to be solved; their tolerances are unchanged.

Three independent probes change initial reserve mass by +2 kg, its initial
temperature by +1 K, and perigee by −0.05 km. The measured Jacobian maps those
inputs into reserve mass, reserve energy and receiver-fill residuals. One
external Newton step gives:

| Coordinate | Correction relative to the thermally resized worksheet |
|---|---:|
| Initial reserve mass | +77.8661 kg |
| Initial reserve temperature | −1.03303 K |
| Perigee altitude | −0.0712605 km |

The explicitly scaled Jacobian has condition number **7.79**. Corrections are
inside the declared 200 kg / 10 K / 0.25 km trust region. Every evaluation is
one forward cycle; no candidate iterates through repeated orbits internally.
The final receiver target still comes from the preceding volume calculation;
it is not reset after seeing the output pressure.

## Accepted numerical comparison

| Quantity | 60% source | 40% corrected case |
|---|---:|---:|
| Perigee altitude | 84.9992 km | **84.9280 km** |
| Apogee altitude | 2,000 km | 2,000 km |
| Dry mass | 17,538.1 t | **22,988.1 t** |
| Net new useful liquid per orbit | 3,628.60 kg | **3,673.76 kg** |
| Operating-orbit payoff | 355.878 days | **460.731 days** |
| Solar area | 1.965 million m² | 2.867 million m² |
| Battery energy rating | 355.446 MWh | 526.296 MWh |
| Warm-store mass | 556.435 t | 947.265 t |
| Warm-radiator physical area | 35,907.9 m² | 55,571.8 m² |
| Initial gaseous reserve | 3,018.04 kg | 3,597.53 kg |
| Propellant consumed | 3,482.77 kg | 3,525.57 kg |

The **42.80 kg** propellant increase in the final row is caused by the slightly
deeper, denser pass during receiver matching. It is distinct from the efficiency
change, which leaves propellant unchanged when the orbit is held fixed.

The corrected receiver peaks at **5,968.70 Pa**, within 0.101 Pa of its target.
Capture is **99.97982%**; modeled missing supply is 1.454 kg. Minimum available
feed capacity during thrust is **1.435 times** commanded demand. The warm store
peaks at 447.31 K. All commanded thrust is supplied.

Reserve closure is within the existing per-species tolerance: the largest
species residual is **0.0803 kg** and total reserve drift is 0.1063 kg; reserve
energy drift is 0.0446 MJ. Battery and warm-store endpoint residuals are −1.546
and +1.491 MJ. These are tolerance-qualified periodic results, not exactly zero
roots. Integration refinement changes payoff by **0.00003667 day**.

## Where the additional 5,450 tonnes goes

| System | Added dry mass, t |
|---|---:|
| Solar generation | +1,503.20 |
| Batteries | +1,139.00 |
| Thrusters | +769.31 |
| Warm thermal store | +390.83 |
| Bus/power distribution | +370.98 |
| Warm radiators | +196.64 |
| Pressure vessels | −9.92 |
| Existing contingency convention | +1,090.01 |
| Collection racks, compressors, cryogenic equipment | 0 |
| **Total** | **+5,450.05** |

Vessel mass decreases slightly because changed folded equipment occupies more
of the hull and reduces receiver volume at the unchanged pressure ratings.
That is a packing trade, not free extra storage or a pressure-rating reduction.
The existing equipment mass rules have not become measured hardware scaling
laws merely because this coupled trajectory closes.

The consequence is economically significant: plausible changes in the propulsion
capability assumption can dominate many individual collection-equipment
improvements. This case is a feasible comparison, **not a new global optimum**.
The [propulsion evidence review](README.md) still identifies the missing matched
air-thruster operating map, lifetime and deployable plume-safe head geometry.

## Reproduction and evidence

```
.venv/bin/python -m investigations.propulsion_calibration.coupled --eta .4 --output results/transient/propulsion_coupled/eta04
.venv/bin/python -m investigations.propulsion_calibration.coupled --eta .4 --warm-capacity-multiplier 1.10 --output results/transient/propulsion_coupled/eta04_thermal
```

Run the +2 kg, +1 K and −0.05 km probes in separate output folders, then
`.venv/bin/python -m investigations.propulsion_calibration.restore` records the
Jacobian and exact corrected command in
`results/transient/propulsion_coupled/restoration.json`. Repeat that command with
`--rtol 2e-9` and a new output folder for refinement. Completed outcomes are
protected from overwrite. The input and compact history of every failed or
accepted candidate are retained; full regenerated trajectories are ignored.

The nominal/tighter cycles take **109/146 seconds**, below the 300-second and
250,000-RHS caps. Global species/energy residuals are below 5e-11 kg and
2e-8 MJ. [The evidence registry](coupled_evidence.json) identifies the exact
archived primary equations and artifact hashes. [Comparison values](coupled_results.json)
are generated by the report script. Issue #10 remains open for the physical
propulsion map and hardware qualification; the published design is unchanged.
