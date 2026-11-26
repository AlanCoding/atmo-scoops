# Finite warm-loop coupling to the spacecraft cycle

This development experiment replaces the ideal warm radiator with the
[finite water/metal network](TRANSIENT_RADIATOR.md). The published v1.0.1 case
is unchanged. It uses the separate, real-water-store development reference as
its starting hardware and orbit.

The primary simulator still integrates one cycle per input. Its optional
`warm_network` port owns water temperatures in the accumulator, supply header,
parallel radiator branches and return header, a common thermodynamic pressure,
and transverse radiator-metal temperatures. Every state must be carried between
cycles. The old lumped warm-energy coordinate is reserved at zero; the network's
complete internal energy enters the global conservation ledger exactly once.
A nonzero old warm-energy state cannot silently be reinterpreted as a new network.

The instantaneous accumulator temperature now sets the main cycle's warm heat
sink: coast compression, cryogenic rejection and propellant thermal exchange see
that evolving temperature. Generated heat enters the accumulator, travels with
finite water flow, crosses finite film/wall/bond resistance, conducts across the
fins, and leaves through their local fourth-power radiation. Retraction removes
exposure, not stored thermal energy. No reset to 340 K or ideal temperature
controller is used.

The declared pump runs at 900 kg/s. Its actual hydraulic requirement is allocated
after propulsion and auxiliary/hold loads and before the compressors. The first
adapter requires full pump payment; a candidate with insufficient power or a
request above its 300 kW installed rating fails explicitly. It does not invent a
partial-flow heat-transfer or transition map. Electricity lost as pump work
becomes warm-loop heat; the battery's additional losses remain in the ordinary
battery ledger. Both are counted once.

Hardware is compiled before integration. The radiator's steel tubes/headers,
aluminum fins, water, pump and support allowance replace the old radiator mass.
The folded stack, header cylinders and pump package replace its old folded
volume. This changes the annulus around the receiver, its radius, rack depth,
usable gas volume and pressure-vessel mass. The valve-only propellant reserve
is unchanged. Store sizing uses 2 MPa initial precharge, 40% initial gas space
and a 3.5 MPa rating. These are declared capability choices, not an optimization.

Checks include complete-cycle species/energy conservation; water-mass closure;
endpoint temperatures, pressure and energy; pump payment; and conservative
pressure-rating and liquid-boiling margins using the calculated hydraulic head.
Temperature recurrence allows 0.1 K, pressure recurrence 1 kPa and total warm
energy recurrence 100 MJ. All other primary constraints remain active.

This is an engineering model, not qualified radiator hardware. Uniform
accumulator mixing and direct heat pickup, equivalent header routing, pressure
skins, thermal contacts, pump specific power, deployment supports and life need
additional evidence. The adapter deliberately refuses simultaneous fixed-rack
coolant and warm-network extensions until their shared package compilation is
implemented. A conditional mass-payoff diagnostic cannot establish a feasible
flight design or circular-apogee product delivery.

## Numerical treatment

The thermal mesh is retained during integration. Exact bounded caches use all
water temperatures and pressure as unrounded keys; cached arrays are immutable.
Perturbing a radiator-metal temperature does not change pump demand or the gas
cycle directly. Its Jacobian column follows from the same water continuity and
energy matrix, finite film/conduction links, and derivative of local `T^4`
radiation. The BDF Jacobian uses those analytic columns and retains numerical
columns for the coupled fluid and spacecraft states. Independent centered
finite differences check every passive thermal column, including the radiation
ledger, at retracted, partly deployed and fully deployed conditions.

The uncached and cache-only attempts both reached the unchanged 300-second
runtime cap. They remain saved unresolved numerical attempts, not physical
failures or payoff results. Their exact source archives are retained. The
analytic-column attempt keeps the same spatial mesh, property tables, physical
equations, integration tolerances and 250,000 full-RHS ceiling. There is no
loosening of closure or removal of thermal storage to obtain a result.

For a carried network, `warm_initial_K` denotes the hardware charging/reference
condition used to establish water volume, nitrogen precharge and shell size.
The actual start-of-cycle temperatures and pressure are the saved network state;
they need not equal that reference temperature. Both are recorded in every run.

## Closing the reserve after thermal recovery

Three explicitly carried cycles bring the warm network's endpoint temperature
change below 0.1 K and its total stored-energy change below 100 MJ. The remaining
reserve mismatch is handled outside the simulator: hold the full thermal state
and all hardware fixed, perturb initial reserve mass by 2 kg at fixed gas
temperature, and measure the mass-residual slope. A one-coordinate Newton step
is accepted for replay only if it stays within 10 kg and its measured reserve-
and warm-energy responses predict compliance with their unchanged tolerances.

This selects a new periodic initial condition. It is not described as an
unmodified physical handoff or as a temperature reset. Every forward evaluation
still integrates just one cycle. The pressure target, orbit, propulsive hardware,
receiver, solar array and battery are unchanged during this correction.

## Fixed-design result

The orbit remains **84.999 × 2,000 km**, with 31.7 m outside diameter and L/D 10.
This is a fixed-design thermal replacement and external initial-condition
restoration, not a new optimizer run. The source is the
[350.699-day water-store case](WATER_STORE.md); the published 306.4-day v1.0.1
case uses different development assumptions and is not the comparison baseline.

| Quantity | Restored coupled case |
|---|---:|
| Conditional operating-orbit mass payoff | 349.481 days |
| Dry mass | 17,222.324 t |
| New useful liquid per orbit | 3,628.500 kg |
| Atmospheric admission fraction | 99.9805% |
| Accumulator water / additional loop water | 222.574 / 66.146 t |
| Physical radiator area / emitting area | 35,906 / 71,812 m² |
| Peak accumulator temperature | 435.506 K |
| Maximum pump demand / installed rating | 228.090 / 300 kW |
| Minimum pressure-rating margin, including hydraulic head | 0.284 MPa |
| Warm energy endpoint mismatch | +53.235 MJ (100 MJ tolerance) |
| Largest thermal-state endpoint mismatch | 0.03995 K (0.1 K tolerance) |
| Pressure endpoint mismatch | +348.254 Pa (1 kPa tolerance) |
| Reserve mass endpoint mismatch | +0.000031 kg |
| Maximum total energy audit error | 0.00665 MJ (0.01 MJ tolerance) |

Before contingency, the revised accumulator adds 75.546 t, the radiator/loop
replaces 123.533 t of the previous allowance, and the reduced receiver radius
saves 0.391 t of its pressure shell. Including the existing 25% contingency,
dry mass decreases **60.473 t**. The folded package grows **285.758 m³**;
after the unchanged packing factor it displaces **408.226 m³** of receiver gas
volume. The payoff improvement is only **1.218 days**. There is no free thermal
inventory or receiver-volume credit.

The three explicitly carried cycles have warm-energy endpoint mismatches of
670.77, 155.26 and 41.45 MJ. On that third cycle the reserve still gains
1.9299 kg. The independent 2 kg reserve-preload perturbation gives a residual
slope of −0.48479 kg/kg; selecting **3.98091 kg** more initial reserve closes
that residual without changing hardware, temperatures or orbit. The complete
network state remains fixed during these two external closure evaluations.

The 8×6 thermal mesh and its component spatial comparison are documented in
[the finite radiator study](TRANSIENT_RADIATOR.md). This coupled study separately
checks time-integration sensitivity. A looser `rtol=1e-8` first cycle misses the
0.01 MJ energy-audit limit; `2e-9` passes. The restored `1e-9` replay reaches the
300-second runtime cap and is unresolved, not a physical failure. Its input and
failure are retained. No physical constraint or runtime limit was relaxed.

A smaller tightening to `1.5e-9` completes in **290.30 seconds**, passes every
current constraint and reduces the maximum energy audit error to **0.00466 MJ**.
It gives **349.480992 days**, a difference of **0.00000393 day** from the restored
`2e-9` case. The same initial states and installed hardware are used. This is
a limited numerical sensitivity check, not a claim that the timed-out `1e-9`
calculation succeeded or that a tighter coupled spatial mesh was demonstrated.

![Finite warm-loop states, loads and explicitly carried cycles](warm_coupled.png)

The [machine-readable comparison](warm_coupled_results.json) retains each
attempt. Diagnostic history quadratures are approximate across switching
events; conservation and endpoint residuals use integrated states and ledgers.
The source archive and [evidence manifest](warm_coupled_evidence.json) preserve
the actual evaluated equations, exact state handoffs and the distinct external
reserve correction. Hardware qualification remains false even when all current
cycle equations pass.

Reproduction uses the local environment. Each named output must be new:

```sh
.venv/bin/python -m investigations.thermal_recovery.warm_coupled_run --rtol 2e-9 --output results/transient/warm_coupled/replay_first
.venv/bin/python -m investigations.thermal_recovery.warm_coupled_run --rtol 2e-9 --carry results/transient/warm_coupled/replay_first/final_state.json --output results/transient/warm_coupled/replay_second
.venv/bin/python -m investigations.thermal_recovery.warm_coupled_run --rtol 2e-9 --carry results/transient/warm_coupled/replay_second/final_state.json --output results/transient/warm_coupled/replay_third
.venv/bin/python -m investigations.thermal_recovery.warm_probe --delta-kg 3.9809136737312816 --rtol 2e-9 --output results/transient/warm_coupled/replay_restored
```

The last command uses the archived third-cycle initial state by design; it
reproduces the saved external closure selection rather than silently taking
the terminal state of the preceding command. Run fingerprints distinguish
historical evidence from any later equation changes.

## Hardware evidence and limits of the mass estimate

NASA's *Fission Surface Power System Initial Concept Definition*, §5.1.6,
reports 1,123 kg for an ISS HRS radiator with **147 m² of total two-sided area**:
7.6 kg per emitting square metre, or about 15.3 kg per square metre of physical
panel footprint. Our counted radiator/loop hardware is 6.56 kg per physical
square metre. The report also discusses lighter composite concepts; that is
not evidence that our proposed support mass or deployment life is achieved.
The area convention matters: comparing our physical area with its two-sided
area would conceal a factor of two. These provide hardware comparisons, not
interchangeable coefficients or a new resized spacecraft result.
[Primary report, printed p. 33](https://ntrs.nasa.gov/api/citations/20100033102/downloads/20100033102.pdf#page=39).

The NASA/Boeing ATCS overview describes a nitrogen-backed bellows accumulator,
which supports the topology of a pressurized expansion cushion. Its pump module
also contains valves, control electronics, heaters and sensors. The cited
353.8 kg module circulates roughly 1.0–1.1 kg/s of cold ammonia; it is not a
bare motor/pump measurement at our 900 kg/s and 435 K conditions. Its mass
cannot validate the proposed 500 W/kg pump allowance. The selected 600 kg
pump/motor and 2 kg/m² support allowances remain declared development targets,
not measured spacecraft hardware properties.
[ATCS overview, pp. 8–10](https://www.nasa.gov/wp-content/uploads/2021/02/473486main_iss_atcs_overview.pdf#page=9).
