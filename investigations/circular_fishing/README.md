# Circular-station fishing: numerical methods and evidence

The consolidated write-up and figures are in
[Fishing for atmospheric scoop divers](../../docs/publication/V2_TETHER_CONCEPTS.md#a-circular-station-fishing-for-four-collectors).
This directory holds the separate orbital screen, not a new primary-model release.

## Scope and inputs

- Release at the circular mothership's own radius, with a retrograde push.
  Release below the station, as in the earlier `tether_orbits` study, is not used.
- Reference collector perigee 83.906 km, fixed inertial mass 2,435.907 t, and
  prescribed integrated drag 2.86516 m/s per pass. The latter comes from
  `v2_reel_capture/reference_results.json`, ultimately the v1.0.2 drag history.
- Four independently operating collectors. Mother mass **four collector masses**
  is a separate chosen parameter, not a consequence of the fleet size.
- Ratios are **mother turns : collector passages**, opposite to the older
  `tether_orbits` label order. The new 4:5 means five passages and approximately
  four station turns; 3:4 means four passages and approximately three turns.
- `lift_to_drag=1` is inward aerodynamic lift, not length/diameter. It is an
  assumed capability at unchanged drag, not a calculated lifting body.
- Point masses, planar two-body gravity, prescribed atmospheric losses, no
  collector propulsion. Neither the product inventory nor tether mass is added
  to the inertial masses. Mother drag, J2, guidance uncertainty and solar/thermal
  processing capacity are outside this screen. The higher apogees do not receive
  a new primary-model sizing calculation.

## Phase and release equations

For mother radius \(r_m\), initial collector perigee \(r_p\),

\[
a_0=(r_p+r_m)/2,\quad
v_{a0}=\sqrt{\mu(2/r_m-1/a_0)},\quad
\Delta v_{launch}=v_{a0}-\sqrt{\mu/r_m}.
\]

Each collector orbit is advanced analytically to its next perigee. Drag reduces
speed by the prescribed Δv. Inward lift rotates the remaining velocity by
`alpha = (L/D) * drag_dv / mean_speed`, without changing its norm. This avoids
adding spurious kinetic energy by an uncompensated radial velocity increment.
The eccentricity vector determines the next apsis location; Kepler's mean anomaly
gives the exact time from the kick to next apogee. With lift, that is not exactly
half the new period. Adding an old half-period and a new half-period is exact
only for the purely tangential perigee-kick case.

Root finding varies mother radius until

\[
\omega_m t_{sortie}-\Delta\varpi-2\pi(N-1)=0,
\quad \omega_m=\sqrt{\mu/r_m^3}.
\]

Here Δϖ is accumulated collector apsis rotation. With lift, exact longitude/epoch
alignment takes priority over a perfectly integer mother revolution count.
Without lift the analytic zero-drag check is

\[
r_m=\frac{r_p}{2[(N-1)/N]^{2/3}-1}.
\]

At final apogee the mother and collector are aligned radially. The code reports
**both** the relative velocity of the two bodies and the mismatch to a radial
line tip moving at `omega_m * r_capture`. These are different. A resonance root
is not proof of a velocity-matched catch.

The pre-capture station follows a controlled circular boundary. Direct launch
has a reaction impulse on that station, reported explicitly. A freely recoiling
station would not follow the prescribed circle; no free impulse cancellation
is credited. The finite-launch refinement below permits externally supplied
station thrust; combining that launch with the resonant return remains unresolved.

## Capture and strength-member sizing

The reusable integrator in `v2_reel_capture/loads.py` starts an ideal taut line
between the bodies at alignment. It applies equal/opposite tension, with central
gravity acting independently on both bodies. The mother is allowed to recoil;
it is not forced to remain circular during payout. The acceleration control input
is on the collector, with mother acceleration `a_collector * M_collector/M_mother`.

Stop at the first maximum line length, a descending 200 km altitude crossing,
or the 100-minute calculation horizon. A horizon/floor exit is not reported as
a successful capture. At maximum length transverse relative velocity can remain.
Engagement impulse, flexible-line waves and retrieval are not simulated.

Uniform fiber sizing uses `A=T/sigma_allow` and `m=rho*A*maximum_line_length`.
The inherited Kevlar assumptions are 1,440 kg/m³ density and 0.75 GPa allowable,
one quarter of nominal 3 GPa yarn strength; material sources and qualifications
are linked in the publication. The estimate excludes electrical conductors,
jackets, reels and finite cable inertia. This is one capture inventory shared
between sequential collector returns. It is not multiplied by four unless the
design actually requires four simultaneous tether systems.

The mother-mass sensitivities hold collector acceleration and encounter states
fixed; the orbit targeting before capture remains the controlled-circle model.
The drag sensitivities vary the prescribed per-pass integrated drag, not actual
perigee or thermal plant inputs. These distinguish orbital sensitivities from
optimizing a new atmospheric collector.

## Finite-pass check

`verify.py` independently integrates central gravity and the saved time-resolved
drag pulse, centered at each predicted perigee. Lift is perpendicular to the
instantaneous velocity, so it does no kinetic work in this inertial model.
Integrated aerodynamic work and torque are checked against changes in specific
orbital energy and angular momentum. After every pass an event identifies the
next apogee, and the finite replay independently retargets station radius.

The retained checks cover 4:5 without lift, 4:5 with L/D = 1, and 3:4 with L/D = 1.
At the frozen impulse-model radii, phase errors are approximately 0.004°.
Retargeting changes the required station altitudes by only 42–58 m. Refinement
from 30 s to 10 s maximum integrator step changes final positions by less than
0.3 mm in these checks. This is numerical convergence of a prescribed pulse,
not validation of the atmosphere, guide mechanism or real flight precision.

`results.json` contains inputs, roots, lift and drag comparisons, failed payout
screens and successful mass estimates. `verification.json` contains the independent
finite-pass checks. Full trajectory arrays and optimizer caches are not saved.

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.circular_fishing.run
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.circular_fishing.verify
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.circular_fishing.draw
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q tests/test_circular_fishing.py tests/test_v2_reel_capture.py
```

Tests cover the analytic zero-drag resonance, lift without artificial energy
creation, position/epoch closure without falsely claiming tip-speed match,
the four-pass phase miss, independent zero-force Kepler replay, and equal/
unequal-mass payout conservation. The added launch tests check integrated force
work/torque, step refinement, target perigee and rejection at the line-length
ceiling. Whole-system payoff, integrated launch/retrieval, station propulsion
sizing and a repeated four-collector schedule are not established.

Validation on 2026-12-04: the 16 targeted orbital/capture/allocation/launch tests pass. The full
suite reports **558 passed and one pre-existing publication-provenance failure**,
concerning the old v1.0.1 asset manifest's deleted drawing document and changed
publication hash. Neither was modified here. All eight cycle resolution/
conservation cases and the Kepler audit pass. No primary optimizer was rerun.

## Collector mass attribution and finite spool launch refinement

`mass_split.py` attributes current v1.0.2 hardware to collection and propulsion.
It retains the complete collector hull and separates the propulsion reserve shell.
Shared solar, battery and thermal fractions come from saved-cycle energy histories;
bus share comes from installed power. `allocation_basis.json` preserves these
fractions and source hashes without tracking the full trajectory. The default
replay requires only compact tracked inputs. With the local saved full history,
`--refresh-history` re-extracts that basis. `mass_split.json` includes every
component, margin allocation and the additional product-processing capital screen.

`refinement.py` retains the original prescribed drag impulse and station mass,
changes collector mass, and retargets the 4:5 and 3:4 roots. It does not resize the
primary model or solve a new atmosphere/thermal cycle. Fixed dry inertial mass is
adequate only for this screen; captured product and substantial cable inertia
must enter a future coupled model.

`launch.py` integrates collector gravity and constant-magnitude tether force
against a circular station held by external thrust. It includes force work and
torque in independent audit states. Before tension, a mechanically imparted small
velocity change starts a half-orbit transfer to an upper/lower staging apsis.
The calculation assumes an ideal available line at that point. It does not solve
slack-line deployment, engagement, cable vibration or reel motor efficiency.
The mother must apply the opposite of its cable force to hold the imposed orbit;
energy/angular momentum of the two bodies alone are therefore not conserved.

The terminal target is a specified osculating perigee, with separate minimum
clearance and maximum line guards. Reaching that target does not establish a
resonant return. Publication tables keep finite-launch and resonant point-release
results explicitly separate. Uniform common-line sizing takes the largest load
and largest length across launch and capture; these need not occur simultaneously.

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.circular_fishing.mass_split
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.circular_fishing.refinement
```

The updated reasoning, numbers and scope are consolidated in the publication's
[collector-only refinement](../../docs/publication/V2_TETHER_CONCEPTS.md#refinement-remove-collector-propulsion-before-judging-the-orbit).

## Publication assets and power-allocation audit

`draw.py` creates three separate figures: `circular_orbit`, `circular_capture`
and `circular_fleet`. They preserve the original 2,436 t flight-reference numbers
and identify that mass in their captions. `draw_background.py` adds three
architecture introductions: `intro_self_propelled`, `intro_trawler` and
`intro_release_catch`. Each has SVG and PNG output in `images/`. Background
geometry is schematic; the trawler is an analogy, not a priority claim or a
calculated continuously connected trajectory. The old combined figure is removed.

```sh
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.circular_fishing.draw_background
```

The mass allocation now records an explicit `power_audit` in its compact basis
and output. It distinguishes delivered electricity (92.8% thrust), used solar
source energy including battery losses (93.3% propulsion), battery-delivered
energy (97.3% propulsion), combined array/battery mass (95.1% propulsion) and
whole-craft dry mass (65.2% propulsion). The battery hardware law takes the larger
of its energy and power mass requirements; this reference is energy-limited.
The source publication ledger has a hash alongside the compact cycle and full
history hashes, so stale ledger edits invalidate replay. Attribution fractions
and the speculative collector mass are unchanged by this audit.
