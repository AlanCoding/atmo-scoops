# Coupled forward-cycle model

## Current reference (2026-12-01)

The selected integrated design is [v1.0.2](../../docs/V1_0_2.md): 9 m diameter,
540 m length, deployable front SiC, four fixed ammonia-fin banks, one shared
radiator and a valve-only aft reserve. The eight-coordinate constrained solve
includes apogee; its accepted source is `ammonia_fins/cycles/orbit_tight10.json`.
Use the [Blender handoff](../../docs/V1_0_2.md#blender-handoff) for current
dimensions and source-specific package export. Its complete cycle passes the
collection, feed, electrical and thermal checks. Earlier model fixtures and
investigation ranges below are not alternative scene dimensions.

## Earlier development changes (2026-11-30)

The active solar schedule now travels `2 sqrt(A)` at the retained 10 m/s:
the first `sqrt(A)` is clearance travel with zero electrical collection,
then the exposed fraction grows linearly over the second `sqrt(A)`.
Retraction reverses this schedule. The 200 km safe-altitude gate remains;
rack and warm-radiator travel rules are unchanged. Both the integrated cycle
and the apogee energy worksheet use the same solar helper. Explicit
`solar_clearance_lengths=0` reproduces the earlier timing rule; default is 1.
This does not model deployment acceleration, settling or motor hardware.
Frozen publication results and archived source packages are not retroactively
relabelled as results of these changed equations.

Geometry validation admits 9–31.7 m outside diameter and L/D 8–60 for the
[extended length study](../../investigations/extended_length/README.md).
These are exploratory input ranges, not structural qualification. Its small-
diameter worksheet preserves the 10 m mouth clearance, 1 m hatch zones and
1.5 m head depths; it charges actual compressor envelopes and annular packages.
No resulting geometry is a frozen Blender reference until a complete cycle
passes collection, reserve, electrical and thermal constraints.

**Earlier plate reference:** [parallel plates](../../investigations/plates/README.md)
with gaseous propellant bypass, independently optimized plate thicknesses, gaps
and inventories, and full plane-Poiseuille resistance charged as compressor
electricity. A 33-coordinate constrained COBYLA solve completed all 99 forward
cycles and terminated successfully. The released feasible history point has a
battery closure reserve and passes three integration resolutions; the exact
solver-returned point failed refined battery closure. See the investigation for
scope, numerical fixes and reproduction. Rod/pressure-coupled models remain
available for comparison. Each candidate still integrates once, without inner
hardware resizing or periodic shooting.

## Evaluation contract and inputs

`simulate(config)` compiles **installed hardware before integrating**. Exactly
one forward trajectory follows. It returns objective, closure residuals,
constraint margins, histories and conservation audits. There is no periodic
shooting loop, hardware resizing, or convergence iteration around the cycle.
Integrator Newton iterations and local property inversions are numerical solves,
not repeated missions. `search.py` evaluates independent candidates externally.

The complete editable input list is
[`configs/transient_reference.json`](../../configs/transient_reference.json).
The typed registry is `transient/inputs.py`. `design` contains installed
capacities, controls and initial conditions; `capabilities` contains technology
assumptions. Lengths are metres, powers explicitly MW, battery energy MWh,
pressures Pa, specific head J/kg, and areas physical m² unless stated otherwise.

| Independent design scalars | Current search disposition |
|---|---|
| Isp; total symmetric burn duration | Varied in first comparison |
| Solar area, battery energy and discharge rating, bus rating | Independent inputs; proposed together with propulsion in the first limited grid |
| Warm radiator area, buffer mass; initial buffer temperature | Independent inputs; energy-scaled areas/masses in first grid |
| Five rack depths, four clear chamber depths | Independent; held in first grid |
| Five initial rack temperatures | Independent; all 330 K in first grid |
| Four suction capacities, heads, motor ratings, vessel pressure ratings | Independent; held in first grid |
| Coast suction capacity and three relative flow areas, total head and motor rating | Independent; three finite blocks, held in first grid |
| Plant kg/s and electrical rating; exchanger conductances | Independent; held in first grid |
| Initial battery SOC, initial liquid reserve, liquid tank volume | Independent; held in first grid |
| Dive-pump stop, coast-plant start/stop, low-pressure cutoff | Independent; held in first grid |
| LN₂ mixing ratio | Supported, zero reference |
| Apogee | Input; 2,000 km comparison |
| Five radii and five common axial/transverse pitches; rack layout; resistance capability | Independent geometry in the inline-bank search, radius ≥0.2 mm; resistance multiplier is an uncertainty assumption, not a free improvement variable |
| Gas/liquid propellant architecture; gas tank volume/count/rating, initial mass/composition/temperature, booster suction/head/motor/UA, jacket UA, feed pressure/flow limits | Independent installed/control inputs for the gas option |
| Perigee, bore, outside diameter, L/D, materials | Scope locks below |

Perigee is fixed at **85 km** in this initial molecular-air implementation.
Atmospheric chemistry, leading-edge life and drag constraints must precede its
release as an optimizer variable. The geometry is 30 m bore, 31.7 m outside,
317 m overall. The materials are SiC then four aluminum racks. Radius and pitch
now float per rack in the [low-Re inline-bank search](../metal_coolers/LOW_RE_BANK.md),
with a 0.2 mm minimum radius and common axial/transverse pitch. Historical
1 mm radius / 10 mm pitch configurations retain their original geometry options.
Array resistance is charged against actual compressor suction. Calibrated slip
and sparse-bank resistance remain pending.

Receiver depth is the remainder after the other chambers, pressure-vessel heads
and installed equipment packages. Pressure rating affects vessel mass, not an
imposed gas pressure. No design can grow the receiver beyond the fixed hull.
Compressor masses use the existing stress-screened axial-bank buildup; motors
are included once. Installed suction/head/power set hardware, not trajectory
maxima. The common 250 kg/m³ machinery packing capability is still a screening
assumption. Shallow dished heads use a membrane stress estimate; buckling,
attachment and hatch qualification remain outside this release.

### Optional allocated equipment annulus

For explicitly packed valve-reserve configurations,
`design.aft_equipment_allowance_m3` fixes the installed volume allocated beside
the main receiver, ahead of the propulsion reserve. It includes installation
packing clearance. Zero retains the historical residual-volume behavior.

The compiler compares `sum(aft_packages_m3) / fill_fraction` with this allocation.
It reports `aft_required_m3`, `aft_spare_m3` and `aft_utilization`; packages that
exceed the allocation are rejected rather than silently shrinking the tank.
The whole allocation, including spare space, displaces the receiver once.
Growing solar/radiator packages inside it changes mass and utilization while
preserving receiver and reserve gas volumes. Changes to front compressor-bank
geometry remain separate axial layout changes.

The [capacity-scaled length survey](../../investigations/length_survey/README.md)
targets 80% utilization of this equipment annulus, in addition to the existing
local packing factor. It scales batch and hardware, derives perigee from the
integrated atmospheric column and validates one cycle per candidate. This is
an outer sizing method, not repeated-cycle closure inside the simulator, and
not proof that detailed package cross-sections or deployment paths fit.

## States, equations and controls

Five volumes each carry three species inventories, gas internal energy and rack
enthalpy. Additional states are battery energy, warm-store energy, three liquid
inventories and five rotor-energy accounts. The gas-feed option adds three
reserve species, reserve internal energy and a sixth booster rotor account.
Those slots remain zero for liquid-feed comparisons. The simulation starts 20 minutes
before perigee and ends at the same phase one orbit later (longer burns can move
that epoch earlier).

For each chamber:

```
dm_species/dt = inlet_species - outlet_species
dU_gas/dt = inlet_enthalpy_flow - outlet_enthalpy_flow
            + upstream_compressor_shaft_power - heat_to_rack
dE_rack/dt = heat_from_gas - deployed_radiation
```

Gas-to-metal conductance retains the continuum/molecular bridging correlation,
actual lattice area, material conductivity, temperature-dependent heat capacity
and Biot screen. The lattice displaces gas and imposes a minimum chamber size.
The open inlet admits or leaks according to support pressure and chamber state.
The spatial shock position is not solved in this lumped model.

Compressor work uses **HEOS N₂/O₂/Ar isentropic enthalpy rise / efficiency**.
Its numerical entropy inversion is checked against the separately bracketed
`RealAir.compress` calculation. The gas-volume energy tables retain variable
heat capacity with a low-density mixture EOS; this is not a full nonideal
mixture chamber solver. A separate HEOS audit quantifies that approximation for
the realized trajectory. High-temperature/vanishing-pressure continuation is
only for numerical trial states; the reference audit must remain in domain.
See the [CoolProp low-level property interface](https://coolprop.org/coolprop/LowLevelAPI.html)
for the property backend and phase specification. A comparison of equations of
state is not physical validation of compressor maps.

Finite rotor energy controls speed; suction scales with speed, and available head
with speed squared. A provisional `1-(required_head/available_head)^2` flow
factor, cutoff and motor power limit determine throughput. Check valves seal
stopped banks. These are **uncalibrated pump-map assumptions**, not evidence that
low-Reynolds-number compressors maintain 75% efficiency. Motor idle losses,
spin-up energy and dissipative braking are counted.

The coast train has three finite suction/head/motor blocks and intercooling,
then a finite-flow, finite-power liquefaction train. The warm exchanger and cold
condenser have UA limits. Liquefaction work integrates sensible refrigeration
and real-fluid species boiling/latent duties with a 15%-of-Carnot capability;
this is a reduced separation/refrigeration model, not a designed air-separation
plant or mixture flash. Its rejection, compressor losses, bus storage losses
and retained thruster heat enter the warm store/radiator **once**.

Power allocation gives propulsion and housekeeping priority, then spin-up, dive
compression and the coast train. Solar output follows deployment and a declared
orbital eclipse geometry. Battery power, SOC and bus capacity limit supply.
Unserved commanded load and insufficient delivered thrust reject the candidate.
The battery is recharged only with actual solar energy. It curtails at its
specified initial SOC; the store and racks bypass radiation near their specified
initial temperatures. These are feedback controls, not terminal-state resets.

A symmetric steered burn uses the independently derived finite-arc impulse
penalty. Required thrust rating is analytically eliminated using the incident-air
impulse, Isp, duration and efficiency **before** integration. Actual delivered
impulse is integrated and must match. This is the small-perturbation,
equivalent-perigee-drag orbital provider, not a fully propagated variable-mass
trajectory. Incident momentum over the mouth is charged even for uncollected
air. A configurable external skin-friction impulse is now added; see the [skin-friction investigation](../../investigations/skin_friction/ANALYSIS.md). Saved historical configurations default to zero skin friction. Fin/base/shape pressure drag and external heating remain unmodeled.

Nitrogen and oxygen supply propulsion in their atmospheric ratio, excluding
argon. Liquid reserve replenishment is deducted before product is counted.
Optional injected LN₂ transfers its mass and liquid enthalpy internally; it is
never fresh captured product.

## Rack hatches, deployment and residual disposal

There is **no mouth door**. After the dive banks stop, intermediate volumes vent
with a specified 10 s blowdown timescale; the receiver does so after processing.
After 120 s the remaining gas is discarded and charged as loss only if pressure
is below 100 Pa. Racks then deploy through pressure hatches. A high-pressure
receiver cannot radiate its rack through a fictitious open hatch while retaining
its gas. Vent-port geometry and hatch mechanism mass need detailed refinement;
the blowdown model is a capability assumption, not a resolved nozzle solution.

Motion time is `sqrt(physical_area)/10 m/s`; partial deployed area supplies partial
radiation or solar collection. Racks retract before the next cycle. Metal
wetted emitting area and deployment footprint are distinct. No deployed area
is physically unbounded without a time penalty.

The warm thermal store currently uses a **generic sensible-storage capability**:
2 kJ/kg/K, 340–450 K range and 800 kg/m³ packaging. This is not a qualified
ammonia inventory; ammonia near its critical region must not be represented by
that constant-cp model without a separate property/tank design.

An optional `capabilities.warm_store_model="water_accumulator"` replaces that
inventory with HEOS liquid water plus a separated nitrogen cushion and pressure
shells. `design.warm_store_kg` then denotes water alone; installed mass also
includes nitrogen, shells and an explicit support allowance. Pressure and
expansion are solved from a rigid-volume equation; total internal energy stays
in the existing warm-state coordinate. Pressure rating, bounded properties and
package displacement are enforced. See [the component model and coupled
comparison](../../investigations/thermal_recovery/WATER_STORE.md). This is not
a complete replacement for the finite-flow radiator/transport hardware.


## Objective, closure and numerical domain

```
net_useful_liquid = sum(final_liquid_species - initial_liquid_species)
payoff_days = dry_mass * orbit_period / (86400 * net_useful_liquid)
```

Each species reserve must be restored. Surplus is implicitly offloaded in the
**operating orbit**, returning liquid inventory to its initial value. Circular-
apogee delivery remains unimplemented; `delivered_payoff_days` is null.

A trajectory must also satisfy periodic rack enthalpies (500 J/kg each), battery
and warm-store energy (100 MJ each), residual gas (0.1 kg and 0.01 MJ), rotor energy
(0.01 MJ), and relative delivered impulse (1e-4). The tolerances are declared
numerical acceptance scales, not exact mathematical equality. Materials,
pressure ratings, battery reserve, warm-store temperature, tank capacity,
positive product, Biot number and thermodynamic domain are additional constraints.
Failed candidates get no accepted operating payoff, only a labeled diagnostic.

Species and whole-system energy ledgers include inlet/vent enthalpy, solar
energy, radiation, thrust exhaust, tank heat leak, liquid enthalpy, and rotor
energy. They must close independently. Accepted-step states are included in
path checks as well as requested output times; this is a numerical screen, not
an analytic certificate of continuous-time extrema.

Trace inventories start at 0.001 Pa. A 1 g temperature regularization handles
the singular zero-gas limit without adding mass to the conservation ledger.
The continuum inlet is tapered between 200 and 250 km and disabled above that;
this is an explicitly unmodeled exospheric tail, **not a mouth closure**. Its
incident mass is reported, and its momentum is still charged. Timestep and trace-
regularization sensitivity belong in the numerical validation report.

## Outstanding work before a broad optimum

- Calibrated off-design/stall maps, low-Re efficiency, module choices and finite
  coast heat-exchanger dynamics; measured hardware mass comparisons remain vital.
- Validated multirow/slip lattice resistance, deployable structure/actuators, vent and pressure-hatch
  mechanisms, vessel buckling, and full three-dimensional package layouts.
- Reacting inlet, thermochemical recovery, calibrated skin friction and remaining external pressure drag, wall heating and flight stability.
- Real warm-loop fluid/store selection, refrigeration package calibration and
  actual separation cycle; robust eclipse/array pointing scenarios.
- Nonideal mixture chamber EOS when extending pressure/temperature/composition
  beyond the low-density audited regime; full orbital/export/return provider.
- Broad outer optimization of stage allocation, installed capacities, schedules
  and initial states. The first six-case search is a limited co-design screen.

The evaluator also returns the explicit surplus offload and liquid reserve map. It applies the independent property-domain audit before granting an accepted payoff. Optional LN₂ injection is species/enthalpy conservative; a dedicated injection hardware/flow-limit model remains pending. Numerical controls include a Jacobian differencing step and an RHS evaluation budget; an exhausted budget is reported as unresolved, not physical infeasibility.

See [mass allowance definitions](MASS_ALLOWANCES.md) for bus, rack mechanisms and contingency. The [GitHub issue queue](https://github.com/AlanCoding/atmo-scoops/issues) covers gaseous propellant bypass, pressure-loss-constrained pitch and the geometry handoff.

The [gas-reserve branch](../propellant_feed/GAS_RESERVE.md) conserves mass and enthalpy through coast refill and next-pass drawdown. It shares the coast compressor and warm loop with the product branch; only the product branch pays liquefaction. See the [coupled comparison](../../investigations/feed_pitch/RESULTS.md).

## Fixed-hardware environmental scenarios

`simulate(config, environment={...})` accepts separate `density_scale`,
`solar_scale`, `inlet_mass_fractions` (N₂/O₂/Ar), and `absorbed_flux_scale`.
Defaults reproduce the nominal model. Compilation precedes disturbance
application: solar watts/kg and installed thrust rating do not change with
weather. The burn remains the installed nominal command, while its restoration
residual uses the disturbed atmospheric impulse under the selected reduced
exterior law. Temperature, trajectory and the external gas-property approximation
are otherwise retained; this is not a reacting/three-dimensional weather solver.

[The ten-case investigation](../../investigations/robustness/README.md) distinguishes
path limits, complete collection, fill targets, species inventory drift and orbit
restoration. Environmental values belong in evaluation/cache identity. Existing
optimizer workers still invoke the nominal default; an environmental study must
not reuse a nominal cache key. Transient state drift is not automatically a
failed hardware design, but it prevents a steady-payoff claim until a valid
repeated-operation policy is demonstrated.

### Explicit successive-cycle state and commands

`simulate(..., initial_state=state, controls={"burn_s": seconds})` carries the
40-entry physical vector documented in `transient/carry.py`. Ledgers are reset;
inventory, energy and rotor states are not. The default remains one forward cycle
from declared design initials. Result `physical_state` exposes pre/post-offload
states; `controls` records runtime duration, unchanged installed thrust rating and
actual finite-arc restoration factor. `inputs.design` continues to identify the
nominal hardware sizing design. Consumers must use `controls.burn_s` when plotting
or auditing a changed burn, rather than assume design duration was executed.

[Five-pass validation](../../investigations/multi_pass/README.md) checks actual
handoff, independent cumulative conservation and two deterministic disturbance
sequences. Runtime controls never recompile larger propulsion hardware. Current
feedback only adjusts centered duration with known density and uses existing
SOC/thermal controls; it does not change perigee without maneuver accounting.

## Optional distributed warm-loop state

The development [`warm_network` interface](../../investigations/thermal_recovery/WARM_COUPLED.md)
replaces the lumped warm-energy reservoir and ideal radiator together. It
compiles physical water/metal inventory and folded packages before one forward
cycle, allocates pump electricity, feeds the live accumulator temperature back
into compression/processing, and carries all fluid/solid temperatures and
pressure. Network energy enters the global ledger once; base state 26 is zero
in this mode. State handoff must include the separate warm-network vector.
The default and published configurations retain their existing behavior.

### Optional forward coast-machinery bay and paid radiator transfer

`design.coast_machinery_bay=1` places the three coast-compressor banks' intact
modules in parallel in a dedicated bay after the fourth dive bank. Bay length is
the largest bank length plus twice `coast_bay_end_clearance_m`; it is subtracted
from main receiver length. Coast-module package volume is removed from the annular
charge, not charged twice. Other equipment keeps the allocated annular budget.
A central receiver-pressure transfer duct is sized to four times the last dive
bank's nominal suction area at the existing 100 m/s axial design velocity. Its
internal gas joins the lumped receiver inventory; its pressure wall/support mass
is charged with the same screening allowables as the vessels. The reported main
tank gross volume excludes this separate duct. The duct adds no new dynamic state.
Manifold losses and transfer transients are not separately resolved. Discrete
module/duct/bore fit is checked by `investigations/packing_9m/layout.py`, not inferred
from the sum of package volumes. A turned-off bay preserves historical geometry.

`design.radiator_clearance_m` adds a folded-carrier translation before exposed
radiator area grows. With `s = sqrt(A)` and deployment speed `v`, exposure at time
`t` after the safe-altitude boundary is `clip((t - clearance/v)/(s/v), 0, 1)`.
The same absolute-phase rule retracts area before moving the folded package back
inside. Both transitions are explicit integration boundaries when clearance is
nonzero, and the warm-network Jacobian uses the same exposure. Zero preserves the
previous radiator schedule. The new 9 m candidate pays a 400 m translation budget
and checks its proposed carrier paths against it; this is a travel-time allowance,
not a drive or support-structure qualification.
