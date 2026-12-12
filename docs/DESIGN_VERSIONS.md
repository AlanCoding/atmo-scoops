# Design snapshot register

Use **v1.0.z** for reviewed integrated-design snapshots. Acceptance, numerical
validation and a Git commit are separate statuses. Rejected candidates are kept
under unique names and never silently relabeled as the accepted design.

| Label | Status | Definition |
|---|---|---|
| v1.0.0-alpha | Historical concept, not a numerical design | [LN₂-mixing retention concept and the pivot to solid cooling](publication/V1_0_0_ALPHA.md). |
| v1.0.0 | Frozen historical publication snapshot, formerly v1.0 | Original approximately 278-day plate case 72; preserve its inputs. Historical implementation discrepancies do not imply architecture approval. |
| v1.0.1-rejected-boosted | **Rejected** | Corrected staggered-plate checkpoint e88f733, 275.7 days, with four boosted reserve spheres and a refill compressor. [Frozen archive and SVG](design_archive/v1.0.1_rejected_boosted/README.md). |
| v1.0.1 | **Accepted publication reference; numerical design** | Restored 125 m valve-connected aft reserve, narrowed main receiver, 46-variable constrained solve: 306.4 days operating-orbit payoff. [Results](../investigations/valve_reserve/README.md). No release tag. |
| v1.0.2 | **540 m named reference; numerical evidence in main document** | [9 m diameter, skin friction, fixed ammonia fins, one shared radiator and explicit packing](V1_0_2.md). Length is selected, not a demonstrated finite optimum. No release tag. |
| v1.0.3 | **Accepted architecture; numerical reconciliation outstanding** | [Shared high-pressure gas product/propellant bank, five-day delivery, constant-radius central receiver and aft side tanks](V1_0_3.md). No new integrated payoff or release tag. |
| v1.0.4-candidate | **New investigation; not integrated or optimized** | [Independent particulate-quench and first-stage jet-compressor proposals](V1_0_4_CANDIDATE.md). v1.0.3 remains the accepted architecture. |

The owner selected the valve-connected design as v1.0.1. Its numerical source is
checkpoint `5a33ef6`; the [publication kit](publication/V1_0_1.md) identifies the
frozen inputs and validation. Acceptance does not imply hardware qualification. Later accepted integrated changes increment z. v1.1 downstream
coolant tubes and v2.0 tether mothership retain their broader architecture meaning.

The [version document index](publication/README.md) is the publication entry point. The completed restoration plan has been consolidated into the v1.0.1 design document.

## Illustrated design changes

Each image isolates a version's design decision. These are functional details,
not spacecraft overviews or common-scale comparisons. SVGs and PNGs are paired;
[the generator](../illustration/version_changes/draw.py) recreates them.

### v1.0.0-alpha — Direct LN₂ mixing

Cooling adds nitrogen inventory; a closing mouth retains the mixture.

![v1.0.0-alpha — Direct LN₂ mixing](images/version_alpha_decision.svg)

[PNG](images/version_alpha_decision.png)

### v1.0.0 — Solid heat storage

SiC/Al plates take the thermal pulse and deploy during coast; compressors move gas into storage.

![v1.0.0 — Solid heat storage](images/version_1_0_0_decision.svg)

[PNG](images/version_1_0_0_decision.png)

### v1.0.1 — Valve-only propulsion reserve

The main receiver can feed the reserve through a valve; liquid product has its own path.

![v1.0.1 — Valve-only propulsion reserve](images/version_1_0_1_decision.svg)

[PNG](images/version_1_0_1_decision.png)

### v1.0.2 — Fixed downstream fins

Ammonia restores the fixed downstream metal during coast. Front SiC still deploys.

![v1.0.2 — Fixed downstream fins](images/version_1_0_2_decision.svg)

[PNG](images/version_1_0_2_decision.png)

### v1.0.3 — Shared high-pressure gas bank

Coast compression supplies one product/propellant inventory, without liquefaction.

![v1.0.3 — Shared high-pressure gas bank](images/version_1_0_3_decision.svg)

[PNG](images/version_1_0_3_decision.png)

### v1.0.4-candidate — Particles and an optional ejector

Cold solid particles quench the inlet; distributed pockets store them for coast recovery.

![v1.0.4-candidate — Particles and an optional ejector](images/version_1_0_4_quench.svg)

[PNG](images/version_1_0_4_quench.png)

The ejector is a **separate option**, usable with or without particulate cooling:

![One distributed first-stage ejector and motive-gas regeneration](images/version_1_0_4_jet.svg)

[PNG](images/version_1_0_4_jet.png) · [Candidate assumptions and evaluation sequence](V1_0_4_CANDIDATE.md)
