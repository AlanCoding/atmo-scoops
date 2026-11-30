# Development handoff — 2026-11-29

## Owner-requested follow-up — 2026-11-30

The [published-history cleanup](../investigations/repository_data/PUBLISHED_HISTORY.md)
was authorized and pushed with force-with-lease. Whole-branch packed history
fell from 1.46 GB to about 202 MB. Original full trials remain only in ignored
local backups; exact inputs, scalar evidence, source trees, publication assets
and compact regression fixtures remain available.

The active solar model now pays two square-side lengths at 10 m/s, with no
generation during the first length. [The diameter/length investigation](../investigations/diameter_length/README.md)
records the new schedule and 9 m geometry proposals. The corrected 90 m and
135 m forward cycles complete within bounded runtime but miss full collection,
warm-temperature and periodic closure requirements. No 9 m payoff or Blender
length is accepted. The geometric worksheet values are explicitly proxies.
The existing fixed downstream coolant-store implementation uses water; ammonia
requires a colder or otherwise revised loop. Issues #14 and #15 remain open.
The original broader issue-completion run remains stopped; this follow-up does
not claim that the outstanding physical qualification work is complete.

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
