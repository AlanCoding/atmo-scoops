# Accepted capacity-scaled length survey

Conditional operating-orbit payoffs at **31.7 m diameter**, **2,000 km apogee**,
with the existing deployable SiC/aluminum plates. This is a controlled sizing
survey, not a global constrained optimum, a 9 m design or a v1.0.2 release.

**Subsequent thermal qualification:** these results passed the primary blended-bank
cycle, not the independent first-row convection screen. That screen predicts
about 2094 K for the 317 m case, exceeding the provisional 1000 K limit; see the
[new diagnostic](../../modeling/metal_coolers/FIRST_ROW.md).

| Length, m | Perigee, km | Incident gas, kg/pass | Admission | New liquid, kg/pass | Dry mass, t | Payoff, days |
|---:|---:|---:|---:|---:|---:|---:|
| 285.3 | 85.992 | 5,992.6 | 99.9732% | 3,053.7 | 16,311.1 | 393.334 |
| 317.0 | 85.277 | 6,780.8 | 99.9785% | 3,456.5 | 17,467.8 | 372.109 |
| 348.7 | 84.645 | 7,564.8 | 99.9824% | 3,857.1 | 19,113.0 | 364.843 |
| 380.4 | 84.079 | 8,344.4 | 99.9847% | 4,255.4 | 20,776.9 | 359.464 |

![Payoff and batch versus length](survey.png)

Each selected case passes the unchanged forward-cycle constraints, including
99.9% admission, full required reboost impulse, reserve feed, periodic
inventory and thermal/electrical recovery. Admission is not identical to
retained inventory: small coast purge/backflow losses are counted below.
Reboost propellant is deducted before calculating new liquid. Initial reserve
gas is not credited as new production. Export to circular apogee is not included.

| Length, m | Rack mass, t | Dive motor rating, MW | Main receiver gas, m³ | Reserve gas, m³ | Equipment allocated, m³ | Equipment utilization |
|---:|---:|---:|---:|---:|---:|---:|
| 285.3 | 383.07 | 63.91 | 72,909 | 62,596 | 31,543 | 80.69% |
| 317.0 | 433.46 | 64.36 | 82,498 | 70,829 | 35,800 | 80.25% |
| 348.7 | 483.57 | 70.37 | 92,036 | 79,018 | 40,159 | 80.25% |
| 380.4 | 533.41 | 77.62 | 101,521 | 87,162 | 44,615 | 80.25% |

| Length, m | Skin / incident momentum | Missed incident gas, kg | Subsequent gas loss, kg | Tight replay payoff change, days |
|---:|---:|---:|---:|---:|
| 285.3 | 2.1413% | 1.607 | 1.813 | — |
| 317.0 | 2.1104% | 1.458 | 1.849 | 0.000111 |
| 348.7 | 2.0858% | 1.331 | 1.882 | — |
| 380.4 | 2.0661% | 1.276 | 1.914 | 0.000093 |

Payoff improves **8.61%** from the shortest to longest case.
Absolute skin impulse grows, but its fraction of incident momentum falls
slightly as density and batch rise. The large first-bank displacement does
not scale directly with collected mass: from 317 to 380.4 m, incident gas
rises about 23%, while total dive-compressor mass rises only about 7%.
Solar area grows somewhat faster than the batch because larger arrays take
longer to deploy. These effects are included rather than assumed to cancel.
This range does not establish a finite
optimal length. Plate loss remains the existing compressor-electricity proxy;
inlet, material lifetime, compressor maps and structural qualification are
not improved by numerical closure.

The source corrected-compressor case was 355.878 days on its older solar
deployment and no-spare-volume basis. The new 317 m comparison pays the
equipment headroom and the longer array travel, including the battery
correction below. It is not an apples-to-apples deterioration from length alone.

## Bounded corrections and evidence

The first 317 and 348.7 m seeds met collection but ran out of usable battery
near the end of reboost. Adding **5% battery energy capacity** fits in the
existing equipment allocation, leaving perigee and tank volumes unchanged.
The same explicit capacity allowance is used throughout the survey.

The shortest initial seed admits only 99.21% and is rejected. A separately
recorded 12% increase in its first-bank suction and motor rating is charged
for structural mass, startup energy, battery capacity, array generation
and heat recovery. The batch/perigee is retained, rather than reducing
the production requirement to make inadequate hardware look feasible.
An intermediate 5% bank increase was also rejected for incomplete capture.
These failed proposals are retained as diagnostics without accepted payoffs.

Each case then receives one external two-state reserve correction using the
saved nearby response matrix: initial gas mass and temperature change, while
length, perigee, rack allocation, tank volumes and hardware ratings remain fixed.
Every correction is accepted only after a new forward cycle. There is no
hidden repeated-cycle iteration inside the simulator and no relaxed constraint.

Fourteen forward integrations completed without an integration failure or
timeout, including rejected sizing seeds and two tighter replays. Selected
ordinary cycles took 112–114 seconds; tighter replays took 174–178 seconds.
Both tighter checks change payoff by less than 0.00012 day. The full suite
passes 502 tests; all eight conservation/resolution audit cases also pass.

Exact input families, corrections, scalar results and equation fingerprints
are stored in `ld9/` through `ld12/`. Full trajectories are ignored local
outputs. See [method and reproduction](README.md).
