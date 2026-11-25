# Actual state across successive atmospheric passes

A closed nominal cycle is a useful design target, but weather does not reset the
spacecraft. This extension carries all **40 physical states** through successive
forward cycles. It never solves internally for a preferred initial condition.
The source is the corrected blade-count, approximately 365-day point; published
v1.0.1 remains unchanged.

## Handoff and control contract

`simulate(config, initial_state=..., environment=..., controls=...)` first sizes
hardware from the nominal design. An optional centered `burn_s` command then
changes operating duration and its finite-arc steering penalty, while retaining
installed thrust power, motors, arrays, batteries and vessel volumes. Invalid
commands outside the compiled cycle or overlapping the declared start of coast
processing are rejected. Nominal commands preserve existing behavior.

The result exports initial state, terminal state before offload, and terminal
state after offload. The layout names every entry: five chamber species and
energies, five solid energies, battery, warm store, liquid products, compressor
rotors, reserve species/energy and the optional legacy booster rotor. The active
reference still has **no reserve booster**. The next call receives the exported
post-offload state exactly. Only cumulative diagnostic ledgers restart at zero.

Offload removes the positive liquid increment and its enthalpy at the existing
operating-orbit accounting boundary. Negative liquid changes remain in the
carried inventory. This is an explicitly recorded bookkeeping map; it does not
solve circular-apogee delivery or pay for rendezvous. Initial gas, composition,
solid temperatures, SOC and residual rotor energy are never manufactured between
passes. Configured thermal/SOC targets remain controller setpoints, not resets.

A separate inventory calculation sums actual species and stored energy over all
passes and subtracts every inlet, vent, propellant and offload transfer. This
cross-pass audit is independent of checking each integration in isolation.

## Declared finite-horizon policies

Two five-pass sequences use identical installed hardware:

- **Density:** nominal, +2%, −2%, +2%, −2%. Each atmospheric multiplier is assumed
  known before the burn. A scalar root finds the centered burn duration needed
  at installed power, including its changed energy/angular-momentum steering
  penalty. This is a perfect-information feed-forward experiment, not a weather
  forecast or navigation controller.
- **Sunlight:** nominal, −10%, −10%, nominal, nominal. The existing finite-power
  charger and thermal controllers respond to the actual carried states. The
  schedule does not borrow battery energy from the next pass or quietly add solar
  area. Recovery under later nominal conditions is measured, not assumed.

No perigee change is used. A useful atmospheric-column adjustment would have a
maneuver cost and would alter the encounter trajectory. Those costs belong to
#11; the ±114 m scalar suggestions in #19 are not free control actions here.
The first implementation deliberately tests whether a simple admissible policy
works, and reports where it does not.

## Interpreting success and failure

A trajectory can respect modeled material, vessel, battery and feed limits yet
miss the complete-collection requirement or fail nominal periodic closure.
These are distinct results. The report keeps them separate; it does not redefine
successful collection to accommodate changing weather.

The unchanged default first pass must reproduce the preceding source exactly in
product, payoff and RHS count. Every subsequent pass must begin with the actual
previous post-offload state. No installed hardware signature may change.
Conservation uses the existing 1e-4 kg species and 0.01 MJ energy gates. Each
individual cycle is limited to 300 s and 250,000 RHS evaluations; a timeout would
be an unresolved numerical trial, never a failed physical design.

[Generated results](results.json) and [response plot](response.png) contain the
five-pass outcomes. This experiment does not establish arbitrarily long flight,
a probabilistic atmosphere, a qualified air-thruster map, or a full perturbed
orbit. Accumulated impulse error is retained; the reduced encounter is still
Keplerian. No new steady or delivered payoff is reported for the finite sequence.

## Reproduction

```sh
.venv/bin/python -m investigations.multi_pass.run density --output-root /tmp/atmo-multi-replay
.venv/bin/python -m investigations.multi_pass.run sunlight --output-root /tmp/atmo-multi-replay
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.multi_pass.report
.venv/bin/python -m pytest -q tests/test_cycle_carry.py
```

The runner can resume completed passes only when the complete request hash,
including incoming physical state, scenario, controls and primary source, matches.
Failed evidence is retained and cannot be silently retried in the same folder.
Exact inputs, compact histories, handoff states and conservation reports are
tracked. Regenerable full diagnostic trajectories remain ignored.

## Measured outcomes

| Five-pass sequence | Worst capture | Lowest feed capacity / demand | Final reserve drift | Final battery drift |
|---|---:|---:|---:|---:|
| Alternating ±2% density, adjusted burn | 99.8401% | 1.0182 | −19.873 kg | −0.0071 MJ |
| Two −10% sunlight passes, then recovery | 99.9739% | 1.0598 | +0.00146 kg | −0.0339 MJ |

For the density sequence, burn durations are 1,235.14 / 1,263.58 / 1,206.93 /
1,263.58 / 1,206.93 s. Cumulative reduced-law impulse error is less than 1e-6 N s.
Nevertheless the two denser passes miss the 99.9% collection target. Reserve
inventory oscillates and ends 19.87 kg below its starting value; the second dense
pass has only 1.82% feed margin. No claim of indefinite robust operation follows.

The sunlight result is more favorable than assuming the first deficit accumulates
linearly. Battery energy at the handoff falls 6.280 GJ on the first low-sunlight
pass, then is essentially unchanged on the second. There is enough pre-burn
sunlight to recharge toward the existing 95% SOC setpoint before the next burn;
the deficit is a change in the phase-dependent periodic state, not a new 6.28 GJ
loss on every orbit. Minimum SOC is about 25.43%, versus 26.31% nominal. Returning
to nominal sunlight restores the original handoff energy on the fourth pass.
This is why actual state propagation matters more than insisting that each
weather realization match the nominal initial condition exactly.

Both sequences respect all currently modeled physical path limits. Across all
ten integrations the largest **cumulative** species imbalance is 1.08e-10 kg and
energy imbalance 2.77e-8 MJ. The default first pass reproduces source payoff,
product and RHS count exactly. Each forward cycle takes approximately 158–170 s.
The [immutable evidence manifest](evidence.json) preserves the exact primary
source and compact records for these checks.
