# Finite pressurized-water thermal inventory

An optional primary-model warm store now uses **liquid water, a separated
nitrogen expansion cushion and explicit pressure containment**. This replaces
one generic thermal-capacity assumption; it does not yet replace the radiator
panels, pump network or finite exchanger approaches with qualified hardware.
The published v1.0.1 and default generic-store model remain unchanged.

## Why this is a different component

The earlier [phase audit](README.md) showed that a liquid-ammonia interpretation
fails at the modeled warm temperatures, above ammonia's critical point. Water
can remain subcooled at these temperatures with moderate pressure. A nitrogen
cushion behind a diaphragm accommodates water expansion. It is separate from
both atmospheric inventory and thruster propellant: its installed mass is charged
and it is never credited as newly collected product.

This is a mixed bulk **warm heat buffer**, not the proposed v1.1 gas-contact
solid racks. Existing motors, power electronics, refrigeration and retained
thruster losses heat it. Its transport/radiator circuit rejects that heat during
the coast. The five gas-contact racks keep their existing separate energy states
and deployment schedules in this comparison.

## Closed-volume thermodynamics

At a fixed common temperature, solve pressure from

```
M_water / rho_water(P,T) + M_N2 / rho_N2(P,T) = V_internal
U(T) = M_water u_water(P,T) + M_N2 u_N2(P,T) + M_shell cp_shell T
```

The inventories and rigid outside volume are fixed. Water's expansion compresses
the nitrogen. Work at the internal diaphragm cancels between the two fluids;
there is no external boundary work. Therefore **total internal energy**, not
water enthalpy at an imposed constant pressure, is the conserved cycle state.
`dU/dt = heat_in − radiation_out` retains the existing whole-craft energy ledger.
The shell shares the lumped temperature; support mass receives no heat-capacity
credit. Shell thermal expansion and spatial mixing are not resolved.

Water and nitrogen use CoolProp HEOS properties. The
[IAPWS-95 release](https://iapws.org/technical-guidance/release/IAPWS-95)
establishes a Helmholtz-energy formulation for stable water fluid states.
[CoolProp's water documentation](https://coolprop.org/fluid_properties/fluids/Water.html)
identifies the underlying equation and transport references; the installed
library version is retained in the evidence register. Neither source supplies
pressure-vessel hardware or spacecraft qualification.

Before a cycle, bounded monotone tables invert `U → T` and give `P(T)`; the
simulation performs no new orbit or thermal-reset iteration. Out-of-domain
energy, boiling and unsupported phase states raise errors rather than silently
extrapolate. A pressure-rating path constraint joins the existing temperature,
closure and conservation checks. Physical state carry retains the same energy
coordinate, so successive orbits do not reset the water temperature.

## Reference inventory and packaging

The comparison starts at 340 K and 1 MPa, with 20% of the initial internal volume
occupied by nitrogen. Its declared pressure rating is 3 MPa and thermal maximum
450 K. The 278.217 t water charge is half the old 556.435 t generic store mass;
it is an explicit comparison choice, not an optimized capacity.

| Item | Reference value |
|---|---:|
| Liquid water | 278.217 t |
| Isolated nitrogen charge | 0.703 t |
| Pressure shells | 134.284 t |
| Supports/diaphragm allowance | 26.857 t |
| **Total installed inventory/containment** | **440.061 t** |
| Internal fluid volume | 354.894 m³ |
| Shell solid volume | 16.723 m³ |
| Number of spherical modules | 64 |
| Outer diameter per module | 2.230 m |
| Shell thickness | 16.982 mm |
| Cubical package envelopes, summed | 709.736 m³ |

The global packing-clearance factor applies afterwards, as for other equipment.
Sphere volume is not substituted for its installation envelope. These modules
have not been placed and collision-checked in the existing CAD layout. Ports,
insulation and diaphragm details must fit or enlarge the declared envelope;
the support allowance does not prove that fit.

For inner radius `a`, outer radius `b`, rated pressure `p` and allowable stress
`s`, the ideal elastic spherical-shell solution is

```
b³/a³ = 2s/(2s − 3p)
M_shell = rho_shell V_internal · 3p/(2s − 3p)
```

This sets maximum inner-surface von Mises stress to `s`. The reference uses a
316/316L-like density of 8,030 kg/m³ and a constant 500 J/(kg K) shell heat
capacity. [Cleveland-Cliffs' material bulletin](https://d1io3yog0oux5.cloudfront.net/_3e7a4b78006b9045c25ea6ff60df1a44/clevelandcliffs/db/1190/10513/file/CLF_ProductData_316-316LSS_052021.pdf)
provides the density, room-to-100°C heat-capacity value and typical elevated-
temperature strength. The **100 MPa allowable is a declared design capability**,
not a certified code allowable derived from those typical tests. The reference
extends constant shell heat capacity above the bulletin's stated caloric range;
water dominates thermal capacity. Welds, cyclic stress, local fittings, fatigue,
corrosion and zero-gravity diaphragm life remain open. The selected 17 mm wall
also exceeds that bulletin's listed stock-sheet thickness range; no off-the-shelf
procurement claim is intended.

## Expansion and material sensitivity

At 450 K, water occupies 312.189 m³ and nitrogen 42.705 m³. Pressure reaches
**2.216 MPa**, above water's **0.932 MPa** saturation pressure and below the
3 MPa rating. Usable energy from 340 to 450 K is **137.563 GJ**, versus 122.416 GJ
for the former constant-cp store. Pressure is calculated, not independently
selected at every time.

Reducing initial cushion volume to 15% raises pressure at 450 K to **3.044 MPa**,
which exceeds the same rating. More compact is therefore not automatically
feasible. Increasing it to 30% lowers pressure to 1.736 MPa but increases package
volume to 811.127 m³ and installed mass to 463.583 t at the same water inventory.

For the 20% cushion, 50/100/150 MPa shell allowances give installed masses of
**617.138 / 440.061 / 384.686 t**. The conservative strength case is heavier than
the old generic store despite water's greater heat capacity. These are material-
capability sensitivities, not three measured tank products. The numerical
register retains overpressure cases and does not grant them feasible credit.

## Coupled-cycle comparison

The source is the [355.878-day resized-bank development case](../compressor_map/RESIZED_CYCLE.md).
Orbit, thrusting, collection equipment and power hardware remain fixed. Changed
containment and folded package volume are compiled before the cycle; inverse-
receiver-volume algebra updates the initial valve-reserve inventory and fill
target. No reserve compressor or extra refrigeration stage is introduced.

The first 278.217 t water replay satisfies the existing constraints without a
closure-restoration search: **352.927 days**, **17,392.57 t dry**, and
**3,628.59 kg** useful new liquid per orbit. Warm temperature peaks at **423.358 K**
and pressure at **1.719 MPa**. The final water temperature is 340.00063 K.
Capture is **99.98049%**, all commanded thrust is supplied, and receiver fill
is within 23.90 Pa of its predeclared target (50 Pa tolerance). These are
finite-tolerance numerical results, not an exact periodic root.

A smaller **222.574 t water** inventory gives 352.049 t including containment,
with 567.789 m³ of module envelopes. Its first cycle misses reserve closure by
0.174 kg total (the largest species error is 0.131 kg against a 0.1 kg tolerance).
A +1 kg initial-reserve probe measures a −0.485826 kg/kg response. One explicit
external correction of **−0.357391 kg** restores that residual without changing
hardware, capture tolerances or any temperature limit. The refined species
residual is below 0.00026 kg; reserve energy drift is 0.0480 MJ.

| Case | Installed warm store, t | Total dry mass, t | Peak temperature, K | Peak pressure, MPa | Operating payoff, days |
|---|---:|---:|---:|---:|---:|
| Generic source | 556.435 | 17,538.06 | existing generic history | unspecified | 355.878 |
| Water 278.217 t | 440.061 | 17,392.57 | 423.358 | 1.719 | **352.927** |
| Water 222.574 t, corrected | 352.049 | 17,282.80 | 441.049 | 2.019 | **350.699** |

The smaller case improves the source by **5.179 days**, with nearly unchanged
3,628.59 kg product. It has 8.95 K remaining thermal margin and 0.981 MPa
pressure margin. This is a tested inventory comparison, not a new global optimum.
The two accepted capacities each pass independent tighter integrations; payoff
changes by **0.0000510 / 0.0000499 day** respectively. All six attempted forward
cycles finish in 113–156 seconds under unchanged 300-second/250k-RHS caps.

[Temperature and pressure histories](water_cycle.png) show the physical buffer
state; this pressure is unrelated to the gaseous thruster reserve.
[Exact comparison values](water_results.json) and the
[source/evidence registry](water_evidence.json) preserve both failed and accepted
points. No improved result combines this thermal store with the separate 40%
propulsion sensitivity or explicit five-level refrigerator.

## Remaining heat-transport boundary

The primary radiator still uses bulk-store temperature for its emitting surface.
A real radiator has a temperature gradient; coolant circulation and load-side
heat exchangers need finite conductance, hydraulic power, internal volume,
panel mass and freeze protection. The new inventory does **not** claim to solve
these. Nor does the common-temperature gas cushion prove transient equilibration.
The water option provides a state/pressure/mass interface for these replacements
while leaving the generic reference reproducible. Issue #14 remains open for
that hardware and cyclic material qualification.

## Reproduction

```
.venv/bin/python -m investigations.thermal_recovery.water_screen
.venv/bin/python -m investigations.thermal_recovery.water_cycle --output results/transient/water_store/nominal
.venv/bin/python -m investigations.thermal_recovery.water_cycle --rtol 2e-9 --output results/transient/water_store/tighter
.venv/bin/python -m pytest -q tests/test_warm_store.py
```

The smaller-capacity probe and correction use `--water-fraction .4`, then
`water_restore.py` records the measured derivative and exact corrected command.
Run `water_report.py` after the six named cases to freeze source/evidence and
regenerate the comparison plot. The source archive includes the exact optional
primary implementation; later physics changes must use new named evidence.

Use fresh output folders: completed trajectories are protected from overwrite.
The [material/expansion register](water_screen.json) contains nine cases and
independent direct-property/table checks. On 301 off-grid points, the default
0.25 K table has at most **1.11e-7 K** inversion error and **0.273 Pa** pressure
error; halving spacing lowers these to 3.01e-9 K and 0.00113 Pa. Tests also
check exact shell stress, module/mass scaling, energy conservation, phase/domain
rejection and unchanged generic-reference hardware. Full trajectories are
regenerable ignored artifacts; named inputs, summaries and compact histories
are retained with source hashes.
