# Tether support mass is part of the two-craft problem

The previously solved orbit families did not size a tether. Adding even an ideal
static tether gives a substantial hardware requirement: at the illustrative
**5:4 circular capture configuration**, a 347 km lower tether and equally long
upper tether require **7,884 tonnes of bare cable plus 13,022 tonnes of upper
counterweight** under the declared allowable stress. The loaded diver is
11,909 tonnes. These numbers are not a complete v2.0 design or payoff.

The calculation addresses #18's support/ballast boundary. It uses the
**controlled circular-platform family** from the [orbit investigation](../tether_orbits/README.md),
not that investigation's separate recoiling-mother family. Adding large tether
and counterweight masses to the latter would require resolving its orbital and
attitude dynamics; they cannot be pasted onto its existing resonance roots.

## Material evidence and the actual design assumption

[Kuraray's Vectran HT table](https://vectran.kuraray.com/en/properties/basic-physical-properties/)
reports density 1.40 g/cm³ and yarn tenacity 24.3 cN/dtex, with an in-house tensile
test on specified yarn. Unit conversion gives **2.43 MJ/kg** ultimate specific
strength (`stress/density`). It is yarn data, not a 700 km cable allowable.

The reference divides that value by **three**, giving 0.810 MJ/kg and
1.134 GPa allowable axial stress. Factors two and five are retained sensitivities.
This is an explicit engineering allowance, not a certified safety factor or
measured retention after splicing, radiation, creep and repeated reeling.
Protection, redundancy, joints, handling, reels, capture hardware and dynamic
loads are absent. Decomposition temperature is not an operating-temperature
or fatigue qualification.

The stated diameters are solid-material equivalents. A braided, protected cable
has a different outer diameter, packing volume and effective properties.

## A two-sided support configuration

Choose the mother's circular anchor radius `r_m`, lower capture radius `r_d`,
and an upper counterweight radius `r_u`. All parts rotate at
`omega = sqrt(mu/r_m³)` in this one static configuration. The rotating-frame
inward acceleration below the anchor is

`g_lower(r) = mu/r² - omega² r`.

Above the anchor the outward magnitude is the negative of that expression.
The lower tip tension is loaded-diver mass times `g_lower(r_d)`. A minimum-mass,
uniform-stress cable obeys

`A = T / sigma_allow`, and `dT/dr = rho A g_lower`.

Thus tension grows exponentially with the integral of effective gravity divided
by allowable specific strength. The code integrates that potential analytically
and cable mass by quadrature. Cable self-mass is included throughout; a massless
line that merely transmits the tip load is not used.

A finite upper cable and counterweight balance the lower anchor tension. The
counterweight is solved, not assumed to be an infinite or free mothership. At
this instant, upper/lower tensions cancel at the anchor, and the complete
configuration's gravity/centrifugal force sum vanishes independently. Mother
hardware situated at the neutral anchor has zero effective weight there and
cannot substitute for the remote counterweight without being relocated.
Relocating useful hardware could provide ballast, but its support, wiring,
thermal arrangement and orbital inertia must then change too.

These radii specify the loaded geometry. Elastic stretch and deployment
control must determine corresponding rest lengths. No zero-stretch or capture
precision qualification follows from the stress calculation.

## Upper length trades ballast against more cable

The lower tether remains 347.169 km in the 5:4 case. At the factor-three
allowable, its mass is 3,938 tonnes and its anchor tension is **9.640 MN**.

| Upper/lower length | Upper length, km | Upper cable, t | Counterweight, t | Total added cable + counterweight, t |
|---|---:|---:|---:|---:|
| 0.5 | 173.6 | 2,042 | 28,353 | 34,333 |
| 1 | 347.2 | 3,946 | 13,022 | 20,906 |
| 2 | 694.3 | 6,963 | 4,504 | 15,405 |
| 4 | 1,388.7 | 9,601 | 518 | 14,058 |

Extending the upper cable reduces the end ballast requirement because both
its longer moment arm and its own distributed mass participate. It does not
make ballast/support free. The last row is a **1,736 km total span**, before
reel supports or any finite-motion clearance requirement. This range is a
sensitivity, not a length optimum or a selected machine.

With equal upper/lower lengths, the ideal anchor material diameter is 0.104 m.
That small diameter should not conceal the cable's nearly 694 km total length
and 7,884-tonne mass. The previous equal-mother example assigned only 11,870
tonnes to the entire mother: the 20,906-tonne added support requirement alone
exceeds that kinematic mass input. The orbit must be resized with hardware;
retaining its old recoil trajectory would be inconsistent.

![Static tether mass and tension](tether_support.png)

Across the controlled families, the same factor-three assumption gives:

| Family | Lower length, km | Both cables, t | Upper counterweight, t |
|---|---:|---:|---:|
| 3:2 | 828.2 | 28,031 | 14,464 |
| 4:3 | 490.4 | 13,252 | 13,448 |
| 5:4 | 347.2 | 7,884 | 13,022 |
| 6:5 | 269.3 | 5,307 | 12,792 |
| 7:6 | 220.9 | 3,862 | 12,650 |
| 8:7 | 188.1 | 2,969 | 12,556 |

This introduces a physical hardware trade across the kinematic families.
It does not include changed diver heating, retained product, sunlight or
recharge time at their different apogees. The inherited diver is deliberately
heavy and retains oversized power equipment; it is not an optimized v2.0 scoop.

## Winch work must be separated from orbital control

A separate exact bookkeeping calculation revisits the source **point-payload**
5:4 family. At constant platform angular speed, actuator/mechanical work is
`Delta E - omega Delta H`. Charging the full inertial energy change directly
to a winch would confuse orbital momentum transfer with mechanical work.

| Phase | Inertial energy change, TJ | Orbital control work omega Delta H, TJ | Mechanical work, TJ |
|---|---:|---:|---:|
| Lower to release position | −31.390 | −30.721 | −0.669 |
| Retrograde mechanical release | −11.941 | −12.080 | +0.139 |
| Retrieve captured payload | +45.831 | +44.407 | +1.423 |
| Net | +2.499 | +1.605 | **+0.894** |

The relative release kinetic energy matches the +0.139 TJ mechanical term.
The source net orbital restoration is equivalent to **234.803 MN s** tangential
impulse at the mother radius. Applying that impulse with electric propulsion
still costs electricity and propellant; the 1.605 TJ orbital-work entry is not
its electrical consumption.

Finite motoring and regeneration efficiencies add heat. With 95% motoring and
90% regeneration, this point-payload actuator cycle requires approximately
**1.043 TJ electric work**, instead of the reversible 0.894 TJ. This does not
size motors or storage: lowering, release and retrieval occur at different
times, and their power/torque histories are not interchangeable.

Crucially, these work rows **exclude the newly sized cable and counterweight**.
Combining their static masses with the old point-payload energy numbers would
not close a sortie. Releasing the diver also destroys the static balance above;
the remaining assembly must recoil, move ballast/tether, or apply explicitly
accounted control. A static capture equilibrium is not a reusable release and
retrieval schedule.

## Verification, reproduction and disposition

Tests recover the short-tether gravity-gradient limits
`T_tip -> 3 omega² m L` and `m_tether -> 3 omega² m L²/specific_allowable`.
Independent distributed-force integration matches end tensions; total external
radial force closes to much less than a millinewton. Doubling payload doubles
support mass. At fixed allowable specific strength, changing density changes
solid-equivalent diameter, not mass. Doubling quadrature resolution leaves the
reported mass stable; that numerical precision is not material accuracy.
Rotating-frame work, source energy/angular-momentum balances and motor-loss
heat are checked independently.

```
.venv/bin/python -m investigations.tether_hardware.run
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.tether_hardware.plot
.venv/bin/python -m pytest -q tests/test_tether_hardware.py
```

[Exact inputs, source hash, sensitivities and work ledgers](results.json) and
[compact taper curves](results.npz) are retained. The runner protects existing
evidence; select a fresh `--output` for replay. No primary cycle or publication
asset changes. Issue #18 remains open for distributed-mass release/capture,
finite retrieval, full-system reboost/power and a repeatable cooled sortie.
