# Atmospheric Scoop Divers

Published articles recorded in this repository:

- [Actively Cooled Atmospheric Scoop Diver Concept](https://medium.com/@alanse/actively-cooled-atmospheric-scoop-diver-concept-8ae047bc5bb7) — the v1.0.1 design article.
- [Atmosphere orbital scoop diver literature](https://medium.com/@alanse/atmosphere-orbital-scoop-diver-literature-db3aba700a28) — the separate literature review.

**A reusable orbital factory, fed by Earth's atmosphere.**

The concept was first published on AlanCoding's
[Atmospheric Scoop Divers page](https://alancoding.github.io/concepts/atmospheric-scoop-divers/).
This repository develops its engineering description and numerical analysis.

**Current architecture: [v1.0.3 — shared compressed-gas storage](docs/V1_0_3.md).**
The 9 m × 540 m craft uses a constant-radius receiver, aft side tanks and a
forward shared product/propellant bank sized for five-day deliveries. The main
document contains calculated pressures, a volume schematic and the current
Blender handoff. This architecture is accepted; a new integrated payoff is not
yet established. [v1.0.2](docs/V1_0_2.md) retains its numerical evidence.
The [published v1.0.1 reference](docs/publication/V1_0_1.md) remains frozen at
306.4 days; later model corrections and geometry are not retroactively applied.

The concept is a spacecraft that collects air during repeated 7–8 km/s
atmospheric passes, transfers it into a low-pressure receiver, and compresses
it into shared product/propellant tanks during coast. A front SiC rack absorbs entry heat and deploys through the mouth to radiate
during coast. Downstream aluminum fins stay inside their gas volumes; ammonia
channels recover their stored heat through one shared radiator. The craft unfolds
solar arrays and runs its coast compressor train. Recovered molecular air supplies
electric propulsion for reboost; product leaves as compressed mixed gas.

![v1.0.3 connected volumes and tank pressures](docs/images/v1_0_3_volumes.svg)

**Mouth → shock/diffuser → solid precooling rack → compressor wall → rear gas
storage → coast compression → common product/propellant bank.**

The ambition is sustained production from repeated passes, with the spacecraft
and its thermal inventory reused each orbit. This package asks what that takes:
physical dimensions, compressor duty, heat storage, deployed areas, power,
hardware mass and net production—all connected by explicit balances.

Start with the [illustrated design description](docs/DESIGN.md). Completed
engineering decisions and their numerical evidence live in
[investigations/](investigations/README.md). The active program follows one open-inlet
architecture, with an optional incremental LN2-mixing parameter for analysis.
The versioned scale drawings specify modeled envelopes; they do not qualify
structures, deployment mechanisms or thruster plume clearance.

The [atmospheric-column derivation](modeling/primary/ATMOSPHERIC_COLUMN.md)
explains a central result: hundreds of kilometres of swept atmosphere still
require kilometres of unpumped chamber at the assumed cooled-gas pressure.
Precooling increases density; compressors move that gas into storage whose
pressure is supported by a vessel. Diving deeper increases both available
pressure and admitted mass, so density alone does not solve the volume problem.

The mission metric is time to deliver one dry spacecraft mass of useful
cryogenic liquids into a **circular orbit at apogee**. The implemented metric is
currently dry mass divided by net daily production in the operating orbit.
Circular delivery/return is an open item, so those two metrics remain distinct.
Dry mass has no imposed ceiling. The numerical results are conditional on the
stated component capabilities and flow assumptions; this is a living engineering
model and design specification.

## Unpublished writing and illustrations

[Illustrated version changes — SVG and PNG](docs/DESIGN_VERSIONS.md#illustrated-design-changes).

These are local design documents, article drafts and standalone investigations;
they are not additional published articles. Some are ready to explain a result,
while others retain unresolved design questions. Each numerical result keeps
its own version and assumptions.

| Material | What it contains | Read / view |
|---|---|---|
| **v1.0.2 design** | 9 m × 540 m craft, skin friction, fixed ammonia-cooled fins, one shared radiator, numerical budgets and publication figures | [Main document](docs/V1_0_2.md) |
| **v1.0.3 design** | Shared compressed-gas product/propellant storage, five-day inventory, pressure/volume trade and provisional physical layout | [Main document](docs/V1_0_3.md), [storage investigation](investigations/storage_v1_0_3/README.md) |
| **v1.0.4 candidate** | Independently selectable particulate quench and first-stage ejector, with source handoff and focused illustrations; not yet integrated | [Candidate document](docs/V1_0_4_CANDIDATE.md) |
| **Blender models and illustrations** | Stowed, cutaway, forward-detail and deployed scenes; editable geometry and reproducible renders | [Model instructions](docs/V1_0_3.md#first-blender-model), [source and inputs](illustration/v1_0_3/) |
| **V2 tether concepts — paused** | Circular trawler background, paired elliptical craft, pusher/reel/capture operations and a circular station serving several collectors | [Consolidated publication draft](docs/publication/V2_TETHER_CONCEPTS.md), [paired calculations](investigations/v2_reel_capture/README.md), [circular-station calculations](investigations/circular_fishing/README.md) |
| **Why a scoop needs compression** | Atmospheric-column length, density cancellation, cooling and receiver-volume requirements | [Illustrated analytical treatment](modeling/primary/ATMOSPHERIC_COLUMN.md) |
| **Collection versus propulsion** | Attribution of shared solar/battery mass and payoff; collector-only and continuous-thrust paper comparisons | [Subsystem payoff](investigations/subsystem_payoff/README.md), [collector-only metrics](investigations/collector_metrics/README.md) |
| **Cooling architecture and materials** | Fixed thermal stores and coast coolant recovery; phase-change cores and alternative cooling paths | [Fixed-store concept](docs/V1_1_FIXED_THERMAL_STORES.md), [PCM material survey](docs/PHASE_CHANGE_COOLERS.md), [cooling comparisons](investigations/cooling_options/README.md) |
| **Earlier concept and abandoned article draft** | Clarified LN₂-mixing/door concept and the original 278-day publication kit; not the current design | [v1.0.0-alpha retrospective](docs/publication/V1_0_0_ALPHA.md), [v1.0.0 draft](docs/publication/V1_0_0_ARCHIVE.md) |
| **Literature source notes** | Detailed source comparison behind the already-published literature article | [Comparison notes](docs/publication/LITERATURE_COMPARISON.md) |

The complete supporting collections are linked here so the smaller writeups
remain discoverable without duplicating every technical page in this README:

- [All investigations](investigations/README.md): compressor and cooler studies,
  orbital/reboost trades, geometry and packing, chemistry, structural screens,
  numerical stability, optimizer performance and Jacobian caching. This catalog
  also retains evidence supporting the published v1.0.1 design.
- [All subsystem modeling dossiers](modeling/README.md): equations, component
  references, capability assumptions and model-development specifications.
- [Version/publication index](docs/publication/README.md),
  [version roadmap](docs/VERSION_ROADMAP.md) and
  [source bibliography](docs/SOURCES.md).

Generated `.blend` files and large previews are local, ignored outputs; the
linked Blender instructions identify their folder and reproduction commands.

## The orbit is part of the machine

![v1.0.2 operating orbit and illustrative product pickup orbit](docs/images/v1_0_2_orbit.svg)

The operating ellipse takes about **106 minutes**, with apogee at **2,000 km**.
Perigee is rematched to the selected atmospheric batch. The dashed higher-perigee
orbit illustrates product pickup; phasing, velocity matching and delivery cost
are not solved by drawing intersecting orbits. The [version document](docs/V1_0_2.md)
contains the exact current orbit and collection/reboost schedule.

## Modeling and analysis

| Area | Purpose | Entry point |
|---|---|---|
| Subsystem modeling research | Comparable hardware, real-gas physics, heat transfer and validated replacements for numerical approximations | [Research index](modeling/README.md), [compressor](modeling/compressor/README.md), [metal coolers](modeling/metal_coolers/README.md) |
| Coupled primary model | One forward cycle with finite hardware, evolving gas/rack states and periodic constraints | [Implementation and inputs](modeling/primary/TRANSIENT_IMPLEMENTATION.md), `atmo_scoops/transient/` |
| Legacy scalar model | Reproduce earlier reduced-cycle studies | [Scalar equations](modeling/primary/MODEL.md), `atmo_scoops/scalar/` compatibility gateway |
| Design optimization | Search independent coordinates using the primary model | [Search definition and results](modeling/optimization/RESULTS.md), `atmo_scoops/optimization/` |
| Detailed fluid analysis | Evaluate selected geometries; resolve shocks, cooling, capture and leakage | [Fluid study specification](modeling/fluid/README.md); solver integration pending |
| Flight stability | Fluid forces/moments coupled to attitude, mass distribution and flexibility | [Stability study specification](modeling/stability/FLIGHT_STUDY.md); solver integration pending |

Detailed fluid and stability simulations are **outside the optimization loop**.
They can supply reviewed coefficient tables or reduced constraints back to the
primary model. The [scope and evidence limits](docs/MODEL_IMPROVEMENTS.md) describe these
interfaces and missing physics. [Sources](docs/SOURCES.md) separate evidence from
hardware-development targets.

The [coupled forward-cycle model](modeling/primary/TRANSIENT_IMPLEMENTATION.md)
tracks gas and rack states, finite compressors, liquefaction, power storage,
radiation and propellant through a complete orbit. Each candidate compiles its
hardware first and integrates once. The current [v1.0.2 reproduction commands](investigations/ammonia_fins/README.md#reproduction)
include the constrained solve, independent tighter replay, and figure generation.

### Frozen v1.0.1 reproduction

The published [v1.0.1 result](investigations/valve_reserve/README.md)
is **306.4 days**, **12,840 tonnes dry**, and **3,086 kg of new useful liquid per orbit**.
A 46-coordinate constrained COBYLA solve terminated successfully and passed a
tighter-resolution replay. Perigee is selected at **85.804 km**, apogee fixed at
2,000 km. Capture is **99.9787%** of modeled incident supply; the reserve feeds all
commanded thrust without a refill compressor.

The [original 278.02-day plate study](investigations/plates/README.md) remains a
historical reference, not the current layout or payoff. The [comparison](investigations/publication_v1_0_1/README.md)
explains the changed budgets. Neither result includes circular-apogee delivery.

Reproduce the publication with explicitly archived physics, or run the corrected
point with the active package:

```bash
.venv/bin/python -m investigations.model_evidence.command atmo_scoops.transient --config configs/transient_v1_0_1_valve.json --output /tmp/atmo-published-v1-0-1.json
.venv/bin/python -m atmo_scoops.transient --config results/transient/blade_count/restored/config.json --output /tmp/atmo-corrected-reference.json
```

The historical [skin-friction sensitivity](investigations/skin_friction/ANALYSIS.md) adds explicit external drag: a Cf=0.002 capacity proposal gives about 308 days, versus the 285-day zero-skin comparison. Cf is an illustrative scenario, not a calibrated prediction. Current development is tracked in the [issue queue](https://github.com/AlanCoding/atmo-scoops/issues).

That v1.0.1 geometry is fixed at 30 m bore and 317 m overall length.
Later [grouped sizing studies](investigations/coupled_sizing/RESULTS.md) vary
pressure/batch and total rack inventory while preserving explicit subsystem
interfaces. Their original equations are also archived. None is a global
optimization of every component capability. Read the
[implementation assumptions](modeling/primary/TRANSIENT_IMPLEMENTATION.md) and
[fixed-hardware environmental tests](investigations/robustness/README.md) alongside
the numerical claims.

## Run the scalar cycle

Use the project-local virtual environment:

```sh
.venv/bin/python -m atmo_scoops --config configs/finite_rack_reference.json
.venv/bin/python -m atmo_scoops --config configs/reference.json --front-depth 100 --rear-depth 25 --output results/short_front.json
.venv/bin/python -m atmo_scoops --mixing-ratio 0.1 --mixing-path fixed_rack
.venv/bin/python -m atmo_scoops --write-config configs/my_design.json
```

Lengths are physical metres, including rear tank heads; temperatures are kelvin.
Front depth is a minimum and expands if needed to fit its rack. Independent rack
masses and wire geometry are in `racks`; equipment envelopes and deployment
speed are in `packaging`. The current path does not use a fixed machinery bay.
Configurations separate geometry, hardware/performance/process capabilities,
atmosphere, inlet capabilities, operating controls and mixing. Unknown input
names are rejected. The 250 m reference front is a comparison coordinate,
not a selected dimension.

```python
from dataclasses import replace
from atmo_scoops.system import Design, simulate
from atmo_scoops.mixing import Mixing

result = simulate(replace(Design(), front_depth_m=100),
                  mixing=Mixing(ratio=0.1, thermal_path="fixed_rack"))
print(result["outputs"]["operating_mass_payoff_days"])
print(result["outputs"]["mixing"])
print(result["constraints"])
```

The continuous inlet computes admission, reverse leakage and pump cutoff on
both legs. Useful pump speed declines toward its ultimate pressure. Mixing
balances enthalpy and reserves coolant for the next pass before counting new
product. `simulate` writes no files; its output records exact inputs, component
masses, deployed areas, production and constraint margins.

The earlier [altitude sensitivity](investigations/altitude_sensitivity/ANALYSIS.md)
compares 50–150 km perigees before finite racks and package constraints. Use the
[finite-rack investigation](investigations/altitude_sensitivity/FINITE_RACK_LIMITS.md)
for the current constrained reference.

## Transient chamber laboratory

The [standalone chamber experiment](investigations/chamber_transient/README.md)
plots gas pressure, temperature, density, inventory and metal temperature through
an atmospheric pass and 40 minutes into coast. Edit each chamber's empty/rack
volume, rod geometry, initial temperatures, compressor controls and liquefaction
feed withdrawal independently. It is separate from the primary payoff model. A [constrained allocation search](investigations/chamber_transient/OPTIMIZATION.md) compares rack and empty volumes using an explicit mass/product proxy.

```sh
.venv/bin/python -m atmo_scoops.chambers --config configs/chamber_transient_reference.json
```

## Reproduce analyses

```sh
.venv/bin/python -m atmo_scoops.studies.incremental_mixing --workers 4
.venv/bin/python -m atmo_scoops.studies.incremental_mixing --sensitivity --workers 4
MPLCONFIGDIR=/tmp/atmo-scoops-mpl .venv/bin/python -m atmo_scoops.studies.mixing_report
.venv/bin/python -m atmo_scoops.studies.column_physics
MPLCONFIGDIR=/tmp/atmo-scoops-mpl .venv/bin/python -m atmo_scoops.studies.orbital_diagram
.venv/bin/python -m atmo_scoops.studies.current_cycle
.venv/bin/python -m atmo_scoops.studies.compressor_refinement
.venv/bin/python -m atmo_scoops.studies.altitude_sensitivity
```

The [incremental mixing conclusion](investigations/incremental_mixing/ANALYSIS.md)
compares ratios with equal control freedom, counts coolant restoration and
reports sensitivity thresholds. Broader geometry searches use the same active
model; [their definition](modeling/optimization/RESULTS.md) states current
coordinates and limits. No revised whole-vehicle optimum is claimed here.

Passing the numerical screens does not establish omitted shock, heat-transfer,
aerodynamic or structural performance. The original decision experiments are
preserved separately with frozen inputs/source so later model changes do not
silently rewrite their evidence.

```sh
.venv/bin/python -m pytest -q
.venv/bin/python -m atmo_scoops.audit
```

The [rack-material comparison](investigations/chamber_transient/MATERIALS.md)
reoptimizes these allocations for FeCrAl or SiC up front and aluminum downstream,
including density, heat transfer and radiative reset time.

The [gas-reserve and rack-spacing study](investigations/feed_pitch/RESULTS.md) adds an explicit gaseous propellant branch and independently spaced transverse racks with coupled pressure loss. See the [physical flow diagram](docs/images/feed_racks.svg) and [concept geometry export](results/transient/feed_pitch/geometry.json).

- [Staged refinement](investigations/staged_refinement/README.md): active gas bypass first, then gated pressure-loss, pitch and radius releases.
- [Earlier joint radius/pitch experiment](investigations/rack_radius/RESULTS.md): retained research, not the active reference.

Publication assets for the published snapshot: [v1.0.1 design and publication reference](docs/publication/V1_0_1.md), including selected-reference figures, numerical tables and the valve-only layout.

Accepted v1.0.1 publication reference: **306.4 days operating-orbit payoff**, with a 125 m valve-connected reserve. The 46-variable constrained solve completed successfully. See the [results and validation](investigations/valve_reserve/README.md) and [v1.0.1 scale drawing](docs/images/v1_perigee_scale.svg). The 275.7-day boosted-reserve candidate is [rejected and archived](docs/design_archive/v1.0.1_rejected_boosted/README.md). Circular-apogee delivery remains unmodeled.

Development work, dependencies and acceptance criteria are tracked in the [GitHub issue queue](https://github.com/AlanCoding/atmo-scoops/issues). The [implemented staged worksheet](investigations/design_worksheet/README.md) and subsequent investigations are development results; the published v1.0.1 snapshot remains frozen.
