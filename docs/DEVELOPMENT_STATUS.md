# Development handoff — 2026-12-01

## Current reference — 2026-12-01

The owner selected **540 m length at 9 m diameter** for [v1.0.2](V1_0_2.md).
That main document now owns the current architecture, budgets, figures and
publication material. Its [ammonia-fin calculation](../investigations/ammonia_fins/README.md)
owns optimizer/replay evidence. The former scope plan and three overlapping
ammonia progress documents have been consolidated. The milestones below retain
historical context and should not be read as the latest reference values.

Implemented: calculated skin friction; complete-collection batch/perigee sizing;
fixed downstream 12 cm aluminum fins and real-fluid ammonia with coast recovery;
deployable front SiC; one shared radiator field; explicit annular packages and
coast machinery bay. Wider-search repair uses fresh local Jacobians, immutable
line-search derivatives and bounded steps. Solver status and cycle acceptance
are recorded separately. Exact current status is in the main version document.

The issue queue has not been refreshed as part of this publication consolidation.

The subsequent [performance/apogee check](../investigations/ammonia_fins/README.md#runtime-and-restored-apogee-coordinate)
adds bounded exact-state caches: a nominal cycle falls from 196.6 to 138.4 s,
with identical numerical histories and solver steps. Apogee was unintentionally
held at 2,000 km in the release search; the corrected primary driver exposes
eight coordinates and its 5/2.5 km derivative probes pass. The free-apogee search
now converges at **1,314.3 km**, with **415.400 days** on the accepted tighter
replay. Length stays 540 m. Battery recharge limits lower apogee within the
installed-capacity family; the sampled eclipse boundary limits physical precision.
The final warm start took 15.48 minutes, but all search attempts together took
approximately 138.4 minutes, plus 3.81 minutes for the tighter replay. This is
not a return to fast global optimization. See the
[complete campaign record](../investigations/ammonia_fins/README.md#free-apogee-campaign).

Further issue work is stopped at the owner's request after finishing the current
bounded delivery investigation and generated-data cleanup. The GitHub queue has
**24 closed issues and 12 open issues**. Open means that remaining physical or
integrated acceptance criteria are not established; it does not mean no work
was completed on that subsystem.

## Completed numerical foundations

- Working constrained optimization, explicit feasible-start restoration,
  independent tighter replay, historical equation provenance and bounded jobs.
- Staged sizing worksheet, subsystem correction-map checks, pressure/batch/
  compressor sizing, derived valve-only reserve, and exploratory length/apogee
  continuation. Published geometry and results remain separate.
- Front-rack axial thermal checks and a distinct thermal preference/constraint
  interface; no melting-point-only reusable-life claim.
- Corrected compressor blade-count/mass/inertia accounting, carried multi-pass
  state, and numerical property/Jacobian improvements with conservation checks.
- Plate-size, alternative-cooling, atmospheric sensitivity and tether release/
  capture-family studies, each with its documented scope and limitations.

## Recent component milestones

The [finite warm-loop integration](../investigations/thermal_recovery/WARM_COUPLED.md)
includes real-fluid inventory, expansion/pressure, finite radiator temperatures,
pump electricity and package displacement. Its restored, tighter-replayed
conditional development result is **349.481 operating-orbit days**. The separate
fixed-store cycle has a conditional **358.259-day** result. These are different
comparisons, not a combined optimum or a flight-qualified design.

The [rack support study](../investigations/rack_supports/README.md) quantifies
thermal expansion, mount compliance and aluminum aging exposure. Thermal recovery
does not prove mechanical life. The [mixing study](../investigations/reacting_inlet/MIXING_KINETICS.md)
compares finite-rate chemistry before/after dissociation while preserving
injected inventory and chemical energy; no new inlet-protection credit is given.

The task in progress at the stop request is now recorded in the
[finite-thrust delivery investigation](../investigations/apogee_departure/TRANSFER.md).
The candidate reaches a near-circular 2,000 km orbit in **66.28 hours**, using
**4.486% of initial mass as fuel**. Its 5% fuel allocation runs out on return.
The 10% trial reaches the fixed numerical budget; its return is unresolved.
Neither is a completed rendezvous/return service. Delivered payoff stays unset.

The accepted [v1.0.1 publication](publication/V1_0_1.md) remains **306.4 days**
under its frozen operating-orbit assumptions. The new component work does not
silently replace that reference or establish circular-apogee delivery.

## Remaining issues

| Issues | Remaining work |
|---|---|
| #5, #6 | Consistent achievable plate flow/heat transfer and compressor maps at the actual low-Re/rarefied conditions; hardware mass and off-design loss calibration. |
| #7 | Complete receiver-to-liquid processing integration, real recuperator/separation capability, storage and pressure-dependent coast operation. |
| #8, #9 | Reacting/rarefied exterior and inlet transport; mixing/evaporation, wall catalysis, reusable leading-edge and erosion limits. |
| #10 | Matched air-propellant efficiency/Isp/mass/lifetime, feed capability and plume-clearance hardware. |
| #11 | Phase-aware finite-thrust delivery, rendezvous, return, illumination and full service mass/energy/cadence accounting. |
| #12, #13 | Physical deployment/support/cable geometry and life, structure, thermal stresses, aerodynamic derivatives and flexible flight stability. |
| #14, #15 | Material/coating/cycle-life limits and complete fixed-solid coolant recovery hardware, including joint integration with the other thermal systems. |
| #18 | Full two-craft/tether hardware, capture/retrieval dynamics and repeatable delivered-product sortie payoff. |

Several remaining questions need new hardware evidence or a revised engineering
architecture. Numerical convergence alone cannot close them. In particular,
low-Re compressor capability, local reacting heat transfer, deployment/support
life and complete delivery remain major limitations on a new design release.

## Repository data and validation

The [data audit](../investigations/repository_data/README.md) removed **161.9 MB**
of redundant trajectories from the current tree and unpublished history. Exact
inputs/hashes/summaries and independent validation replays remain. Local copies
and a verified pre-cleanup Git bundle are ignored; nothing was pushed. A commit
mapping preserves traceability to pre-cleanup IDs.

The full existing suite passed with the removed files absent (**482 tests**).
The new delivery tests add **3 passes**, for **485 tests covered**. Recent cycle/
Kepler audits passed all eight cases. No physical acceptance criterion was
weakened to make cleanup or a failed return pass.

### Compact-fixture follow-up

The subsequent [fixture migration](../investigations/repository_data/COMPACT_FIXTURES.md)
replaces the 265.1 MB of full validation/seed histories retained above with
13.3 MB of compact regression fixtures. Inputs, exact scalar results, full-series
statistics and frozen source remain; arbitrary waveform analysis requires
regeneration. A representative archived forward replay reproduced the original
payoff, liquid mass and conservation diagnostics exactly. No physical model or
acceptance tolerance was changed.
