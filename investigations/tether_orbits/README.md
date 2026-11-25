# Tether release/capture families with finite mothership recoil

The 3:2 through 10:9 resonance equations have solutions in the impulsive,
equatorial two-body calculation. **3:2 through 8:7 also satisfy release below
the mothership** for the retained-mass example. The 9:8 and 10:9 roots require
release above it and therefore fail that requested geometry. This is a kinematic
family study, not a deployable tether or a new payoff prediction.

The finite-mass calculation permits the mothership to recoil into an ellipse.
It does not keep a circular mothership orbit by implicitly spending an
instantaneous compensating propulsion impulse. No thruster is installed on the
diver. An explicitly controlled circular-platform calculation is retained as a
comparison, with its external reaction impulse, torque and work all exposed.

## Inputs and resulting families

Start from the verified pressure-family checkpoint, remove only thruster-head
mass and its contingency, and retain **11,870.26 tonnes** of diver dry mass.
This intentionally retains oversized power hardware; it is a traceable heavy
kinematic example, not the v2.0 hardware estimate. Retain 3,035.25 kg of initial
inventory, collect 7,112.51 kg each pass, and apply the source's 1.15116 MN·s
additional skin impulse. These prescribed loads do not yet change with apogee,
thermal history or uncertain atmosphere. Perigee is 84.99924 km.

The following finite-mother cases use mother mass equal to diver dry mass.
The separate sensitivity table includes 3× and 10× mother mass; none is free
ballast. Mother altitude is its release/capture apsis, followed by its other
apsis. Distances refer to Earth radii, not an untracked total-system CM.

| Family | Mother ellipse, km | Diver release, km | Capture, km | Lower capture span, km | Mechanical release Δv, m/s | Release below mother? |
|---|---:|---:|---:|---:|---:|---|
| 3:2 | 4,034–4,353 | 3,336 | 3,253 | 782 | −46.43 | Yes |
| 4:3 | 2,489–2,827 | 2,122 | 2,032 | 457 | −62.24 | Yes |
| 5:4 | 1,738–2,111 | 1,519 | 1,419 | 319 | −78.12 | Yes |
| 6:5 | 1,284–1,697 | 1,151 | 1,040 | 244 | −94.05 | Yes |
| 7:6 | 973–1,429 | 898 | 775 | 197 | −110.01 | Yes |
| 8:7 | 741–1,242 | 710 | 575 | 166 | −125.99 | Yes |
| 9:8 | 558–1,104 | 562 | 416 | 143 | −142.01 | **No** |
| 10:9 | 408–999 | 441 | 283 | 126 | −158.06 | **No** |

In 5:4, the mother receives **+78.14 m/s** recoil and flies its new ellipse
while the diver makes five passes in **8.3658 hours**. At capture the computed
position, tangential velocity, radial velocity and epoch agree. The post-capture
point-mass assembly CM is about 160 km below the mother. Capture does not restore
the original orbit or erase the retrieval/reboost requirement.

Increasing mother mass to 10 diver dry masses moves the 5:4 mother ellipse to
2,073–2,142 km, release to 1,837 km and capture to 1,731 km. This approaches the
controlled-platform limit but carries almost 119,000 tonnes of mother mass in
this deliberately heavy example. It is not a selected design.

## Equations and conservation

For each atmospheric impulse at fixed perigee radius r_p,

`v_after = (m_before v_before + m_air Ω_E r_p − J_extra)/(m_before + m_air)`.

Derive the next ellipse from its new energy. Accumulated elapsed time is the sum
of half the pre-pass and half the post-pass periods for every encounter. A loss
large enough to turn the assumed perigee into apogee is rejected. Capture is
required at the final diver apogee. Its radial velocity is then zero.

Before release the mother is circular. A mechanical release impulse J on the
diver gives −J to the finite mother. The mother period follows from that new
velocity. Two roots determine initial diver apogee and mother release radius:

- total diver flight time = (N−1) mother periods;
- final diver apogee speed = mother apsis angular rate × capture radius.

Both trajectories return to the same apsis direction, giving position/epoch
closure as well as speed closure. The reaction angular impulse
`−J (r_release − r_mother)` is also reported. Translational recoil alone does not
absorb this torque. Tether attitude, counterweight and actuator inertia must
supply it; no flexible-tether stability is inferred from these roots.

In the separate held-circular comparison, the full lowering, release and
retrieval ledgers close energy and angular momentum. For its 5:4 example,
retrieval changes orbital/mechanical energy by **45.83 TJ**, but lowering and
retrograde release return **43.33 TJ** under reversible bookkeeping. Net control
work is **2.499 TJ**, not 45.83 TJ and not just the **0.139 TJ** relative-release
kinetic energy. Of the net, 1.605 TJ is orbital control work `ω ΔH`; the remaining
0.894 TJ is net mechanical work. Losses, regeneration efficiency, installed power
and reaction hardware remain to be charged. These controlled-platform numbers
must not be assigned to the recoiling-mother case without its own retrieval path.

## Sensitivity and verification

At the frozen equal-mass 5:4 design, a ±1% encounter-load perturbation causes
about **10.74 km** capture-position error and **9.15 m/s** velocity mismatch.
A one-second relative phase/clock error gives about **6.81 km** miss. The code
does not retarget release or add hidden diver trim propulsion for these tests.
Nominal roots therefore do not constitute a robust capture strategy.

Tests recover the analytic zero-drag relation
`x(1+x)²/4 = [(N−1)/N]²`, where x=r_p/r_apogee, and verify the infinite-mother
limit, per-encounter momentum, finite recoil, phase closure and independent
whole-sortie energy/angular-momentum identities. All dimensional inputs, roots,
state changes and sensitivity cases are in [results.json](results.json).

```sh
PYTHONPATH=. .venv/bin/python investigations/tether_orbits/run.py
.venv/bin/python -m pytest -q tests/test_tether_orbits.py
```

The [orbit audit](../orbit_audit/README.md) supplies the independent Kepler and
rotation checks. Circular product export in issue #11 is not a prerequisite for
this alternative rendezvous geometry; its orbit-audit portion is. This refines
the original overly broad dependency. Hardware, stored product, repeated cooling,
finite encounter duration, J2/winds, capture guidance, tether attitude and full
sortie restoration remain explicit interfaces to issues #13, #18 and #19.
The diver retains processing, solar, battery and thermal equipment in the mass
boundary. There is no v2.0 payoff or flight-qualified configuration yet.
