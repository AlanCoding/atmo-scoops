# Finite side-wall heat storage and radiation

The optional `wall_thermal_model=lumped` branch gives the cylindrical exterior
its own thermal state. It replaces the prescribed-temperature shear term with
the same conditional laminar law evaluated at the evolving wall temperature.
It does not add skin drag a second time or equate aerodynamic work with heat
absorbed by the wall.

## Heat paths and accounting

For wall heat capacity C, emitting area A and an explicitly specified inward
thermal conductance UA:

```
C dTwall/dt = Qair + A qabsorbed - epsilon sigma A Twall^4
             - UA (Twall - Tbuffer)
Qbuffer_from_wall = UA (Twall - Tbuffer)
```

The two conduction terms cancel exactly in the system energy balance. Exterior
absorption and aerodynamic heat enter the boundary ledger; exterior emission
enters the radiation ledger. Shear impulse has its own integral and replaces
the original side-shear contribution to required reboost. It is not an energy
source inside the craft. Existing finite-thrust geometry still applies.

There is one additional physical energy coordinate, exported and carried between
cycles. Fixed-air reduction preserves it; it is not mistaken for a passive
ledger with a zero Jacobian column. The original disabled branch keeps its
40-state layout. Enabled runs have 41 exported physical states, and reserve,
rack, electrical, gas and wall closure all remain explicit.

The selected source's hull mass is already charged at 4 kg/m². The new branch
assigns a declared fraction of that existing mass to thermal participation; it
does not add a second shell or silently count rack metal as external shielding.
The illustrative capacity is **900 J/(kg K)**, all hull mass participating,
emissivity 0.8 and the existing 80 W/m² absorbed-background assumption.
These are capabilities to examine, not a selected thermal-protection material.
For scale, [NIST's aluminum table](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7429905&Table=on&Type=JANAFS)
gives approximately 899 J/(kg K) near 300 K, but its displayed Shomate fit starts
at 298 K. The constant capacity is **not a validated aluminum fit at 209 K**.

## Passive isolated-wall limit

The first comparison sets inward conductance to zero. It is an adiabatically
isolated inner-face limit, not proof of a massless insulation system or of an
actual wall surviving internal hot gas. No radiator or warm-loop benefit is
credited from the outer wall. A positive conductance is supported algebraically
but requires a real attachment/insulation/coolant model before crediting useful
heat rejection. This one-temperature cylinder also does not resolve the mouth
lip, compressor openings, fins, axial hot spots or front-chamber internal heating.

An explicit scalar component solve selects the periodic initial wall temperature
before the primary run. Because this case has no inward thermal connection, its
wall equation is independent of the internal cycle. A separate algebraic
finite-burn solve adjusts burn duration on the **same installed thrusters** to
match the new integrated shear. Each primary input still receives exactly one
forward integration; there is no hidden primary-cycle closure iteration.

The component predicts **208.58 to 242.84 K**, **4.813 GJ of aerodynamic wall
heat**, and **1.1592 MN s of skin impulse**. The original 600 K wall is a drag
screening input, not a temperature the heating calculation maintains. With this
thin heat pulse, area-average side-wall heating is modest in the stated law.
That observation says nothing decisive about the much more concentrated inlet
or rack leading edge.

The unchanged-preload forward run returns the wall within 0.000001 K of its
starting temperature and restores impulse to about 2e-8 relative. It nonetheless
fails reserve periodicity by **0.242 kg total**, and so receives no accepted
operating payoff. The original default-disabled model also receives an explicit
replay to check that adding this optional state did not change its behavior.
Small preload restoration trials are recorded separately; their input changes
must not be hidden in the unchanged-preload comparison.

Reducing the initial reserve preload by **0.45 kg** restores the implemented
closure bands without changing hardware. This is a small external proposal
motivated by the reserve/main-volume partition, verified by the complete cycle;
it is not an internal state reset. The resulting operating-orbit payoff is
**365.02511 days**, about **0.05423 day** above the default-disabled replay.
New liquid is **3,627.567 kg/pass**, with the same **17,983.706 t** dry mass.
The finite burn changes from about 1,235.14 to **1,235.34 seconds**.

Nominal and tighter forward runs take 113.8 and 153.1 seconds. Their payoff
difference is 0.0000466 day; both pass. In the tighter run, maximum species and
energy audit residuals are 7.64e-11 kg and 9.66e-9 MJ. The wall closure residual
is 0.0000012 K. This establishes the numerical comparison under the stated wall
assumptions, not their physical qualification.

![Finite-wall thermal and shear history](wall_cycle.png)

## Applicability

The boundary uses frozen molecular-air reference enthalpy, Sutherland viscosity,
the existing laminar attached-wall law and its Colburn heating analogy. The
[preceding aerothermal study](README.md) documents their extrapolation limits.
[NASA TP-2914](https://ntrs.nasa.gov/api/citations/19890017745/downloads/19890017745.pdf)
describes the effects of chemical recombination, wall catalysis, transition and
shock interaction that this reduced cylinder does not resolve. Cold bulk wall
temperatures cannot be used as a reusable leading-edge limit or as permission
to descend to arbitrary density.

No new flight-qualified perigee, atmosphere uncertainty bound, fin/base pressure
drag or v1.0.2 release follows from this comparison. It is a conservative
accounting improvement in the sense that energy storage and its closure are
explicit; it is not necessarily a conservative estimate of actual heating.

## Reproduction

```
.venv/bin/python -m investigations.aerothermal_envelope.coupled baseline
.venv/bin/python -m investigations.aerothermal_envelope.coupled wall
.venv/bin/python -m investigations.aerothermal_envelope.coupled wall --preload-delta-kg=-0.45 --output-root results/transient/exterior_wall/restored
.venv/bin/python -m investigations.aerothermal_envelope.coupled wall --preload-delta-kg=-0.45 --rtol 2e-9 --output-root results/transient/exterior_wall/restored
```

All primary runs keep the 300-second/250,000-RHS limits. A changed output root
is required to retain completed evidence. Tests independently check the
constant-temperature shear/heat limit, exact vacuum radiation solution,
conduction cancellation, state handoff and composition-coordinate preservation.
The [exact comparisons](wall_results.json) and [immutable source/evidence manifest](wall_evidence.json)
retain the unclosed unchanged-preload run as well as the restored pair.
