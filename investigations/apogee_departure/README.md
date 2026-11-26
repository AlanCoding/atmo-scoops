# Product pickup at apogee: clearing the next atmospheric pass

A carrier that matches the scoop at apogee inherits its low perigee. A higher-
perigee pickup ellipse has a different velocity at the same position. Neither
an orbit sketch nor a small impulsive delta-v budget supplies that missing
velocity change or the hardware that performs it in time.

For the corrected 85 × 2,000 km reference, an ideal apogee impulse of **45.71 m/s**
raises perigee to 250 km; **460.37 m/s** circularizes at apogee. Those are useful
energy/momentum boundaries, not finite-electric-thrust departure schedules.
The 250 km value here is a declared keep-out altitude for an unprotected product
carrier, not a demonstrated survivability boundary for a scoop.

## A scale-independent acceleration limit

Electric propulsion gives `F = 2 eta P / v_exhaust`. If power-related dry hardware
weighs `alpha P`, even with zero payload, tank, propellant and structure,

`acceleration <= 2 eta / (v_exhaust alpha)`.

More installed power does not remove this ceiling if the hardware mass scales
with it. The current capability assumptions are Isp=1,811.98 s, efficiency 0.6,
thrusters 2 kg/kW, bus 1 kg/kW and arrays 150 W/kg. Thus an always-sunlit solar
carrier has an optimistic limit of **0.00699 m/s²** before charging any payload,
other equipment, shading or atmospheric drag. These are inherited design
assumptions, not a newly qualified propulsion package.

The numerical trajectory starts at apogee with the matching velocity. It integrates
Newtonian gravity and finite acceleration until the first subsequent perigee,
with independent specific-work and torque ledgers. Steering follows the local
gradient that most rapidly raises osculating perigee. For planar state r,v,

`d(r_perigee)/d(v) = [-r_perigee² v + h (-y,x)] / (e mu)`.

This is **instantaneous gradient steering**, not a certified globally optimal
transfer. An independent linear calculation integrates the norm of that gradient
on the unperturbed orbit; it supplies the first-order best-direction reference.
The nonlinear calculation retains the changed trajectory.

| Optimistic power architecture | Acceleration ceiling, m/s² | First return perigee |
|---|---:|---:|
| No thrust | 0 | 85.00 km |
| Thrusters + bus, completely massless power supply | 0.02251 | 231.44 km |
| Thrusters + bus + continuously sunlit arrays | 0.00699 | 130.72 km |
| Thrusters + bus + battery, 1,800 s burn | 0.00914 while firing | 134.13 km |

The battery sweep charges both energy and power ratings, using 150 Wh/kg, 80%
usable energy, discharge efficiency and 1,500 W/kg. It even omits the recharge
system. Among the tested 120–3,000 s durations, 1,800 s gives the highest first
return, about 134 km. Shorter burns need less energy storage but stop too soon;
longer burns add battery mass and continue where perigee-raising authority is
weaker. No initial propellant or payload is hidden in these optimistic denominators.

The local finite-thrust policy needs **0.02540 m/s²** throughout the first half
orbit to reach 250 km. This is a required acceleration for this policy, not a
proof against every possible trajectory or future component technology. The
solar and battery scenarios nevertheless miss the chosen clearance by roughly
115–120 km even under their deliberately favorable mass boundaries.

## Consequences for a delivery architecture

A conventional low-thrust pickup cannot simply be credited with instantaneous
apogee circularization. Options that change the problem include a high-thrust
initial departure, a tether or mechanical exchange, external power with a
suitable propulsion system, or a carrier designed to stow and tolerate further
atmospheric encounters. A lower declared clearance might be viable, but it then
needs atmospheric drag, heating and deployment accounting of its own. It is not
acceptable to select a favorable altitude while leaving a large unfolded array
unprotected in that encounter.

The [protected-carrier follow-up](PROTECTED.md) now integrates that alternative:
under the inherited favorable propulsion assumptions, two to four further
returns can raise perigee above 250 km in 3.86–6.75 hours. It charges finite
propellant and drag and checks stow timing, but does not yet size protection,
complete circularization/return or assign a delivered payoff.

A pickup on an already higher-perigee ellipse would initially encounter a
**45.71 m/s relative tangential speed** for the 250 km example. Absorbing that
speed with a tether or other capture hardware can be investigated; ordinary
rendezvous cannot omit it. The v2.0 tether study addresses a different explicit
mechanical exchange and does not make the reaction disappear.

This calculation does not choose the export vehicle. It does not yet integrate
full circularization, phasing, cargo inventory, return to the diver, finite-burn
propellant mass or fleet throughput. Consequently **delivered payoff remains
unreported**. Operating-orbit production payoff and delivered-product payoff
remain separate. The finding is a first-return constraint that a future mission
extension must satisfy, rather than a fabricated transfer surcharge.

## Verification and reproduction

The perigee gradient is checked against independent small velocity perturbations.
Zero thrust recovers the Kepler period and apsides. Small thrust agrees with the
linear integral. Work residuals are below 1e-7 J/kg and angular-momentum residuals
below 1e-4 m²/s. Reducing maximum step from 20 to 5 s at the clearance boundary
changes first perigee by less than 1e-7 km.

```sh
.venv/bin/python -m investigations.apogee_departure.run
.venv/bin/python -m pytest -q tests/test_apogee_departure.py
```

[Exact source, assumptions and computed cases](results.json) and compact
trajectory files accompany the script. The orbital equations are derived in
`model.py`; no empirical atmospheric coefficient or experimental thruster
qualification is introduced. This completes another numerical boundary for
issue #11, whose coupled orbit, illumination and full delivery work remains open.
