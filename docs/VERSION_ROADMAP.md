# Design version comparison

**[v1.0.3](V1_0_3.md) is the current accepted architecture; v1.0.2 retains its numerical snapshot and v1.0.1 remains the frozen published reference.** The earlier v1.0.1 boosted-reserve
candidate is rejected; the valve-only replacement is accepted. Version labels
identify architecture snapshots, not flight readiness.

| Version | Status | Cooling architecture | Orbital recovery |
|---|---|---|---|
| v1.0.0-alpha | Historical concept | Direct LN₂ mixing; closure to retain gas | Elliptical scoop concept without a closed numerical cycle |
| v1.0.0 | Historical 278-day snapshot | Front SiC and downstream Al plates, directly deployed in coast | Integrated finite-duration electric reboost |
| v1.0.1 | Published 306.4-day reference | Staggered SiC/Al plates with corrected packing | Valve-only reserve and finite-duration onboard reboost |
| v1.0.2 | Owner-selected 540 m reference | 9 m diameter with skin friction; deployed front SiC, fixed ammonia fins downstream, one shared radiator; physical stowed packing | Complete-collection sizing with onboard reboost and internally sized valve reserve |
| v1.0.3 | Accepted architecture; new coupled payoff not established | v1.0.2 cooling retained; five-day shared compressed-gas storage | Common product/propellant bank; forward vessels and aft thruster feed line |
| v1.0.4-candidate | Investigation only | Independently selectable particulate quench and first-stage ejector; downstream cooling/compression retained | Inherits onboard reboost and shared gas storage for comparison; no new cycle result |
| v1.1 | Coupled prototype, no accepted release | Fixed solid heat stores with embedded coast-recovery channels; front SiC deployment remains an option | Onboard propulsion retained |
| v2.0 | Paused concept, no numerical release | Diver retains cooling, processing, solar panels and batteries | Mothership/tether release, capture and retrieval; external reboost on mothership |

The [version register](DESIGN_VERSIONS.md), [publication document](publication/V1_0_1.md)
and [reference configuration](../configs/transient_v1_0_1_valve.json) identify the
frozen inputs and results. The published article is
[Actively Cooled Atmospheric Scoop Diver Concept](https://medium.com/@alanse/actively-cooled-atmospheric-scoop-diver-concept-8ae047bc5bb7).

## v1.0.3 accepted architecture

The [main version document](V1_0_3.md) replaces the stepped receiver proposal:
a constant-radius central receiver has parallel low-pressure tanks aft, while
forward high-pressure capsules jointly store product and propellant. Delivery
is every five days. Pressure and static envelope calculations are reproduced
there; operational simplicity motivates acceptance despite an inconclusive
payoff comparison.

The [storage studies](../investigations/storage_v1_0_3/README.md) retain their
original meanings: the 381.04/381.50-day coupled comparison changes only reserve
storage, with liquid product in both. The earlier all-gas trades store five
passes, not five days. Neither is a new v1.0.3 integrated payoff.

## v1.0.4 candidate boundary

The [candidate document](V1_0_4_CANDIDATE.md) preserves the supplied handoff and
separates particulate quenching from optional single-stage jet compression.
Its 6 m / 85 km screening conditions do not overwrite the 9 m v1.0.3 reference.
Compare neither, either, and both proposals before selecting hardware or
claiming a mass payoff. No numerical model changes are included in this step.
The [illustrated version register](DESIGN_VERSIONS.md#illustrated-design-changes)
shows the specific decisions for each version.

## v1.1 concept boundary

Downstream fixed-store/ammonia cooling is now part of the immediate
[v1.0.2 scope](V1_0_2.md). The v1.1 label preserves broader research history;
it does not postpone this v1.0.2 requirement.

[Fixed solid thermal stores](V1_1_FIXED_THERMAL_STORES.md) retain heat in the solid
during the brief atmospheric pass. Embedded coolant channels primarily restore
that solid during coast through external radiators. This differs from requiring
a large liquid inventory to carry the entire pulse immediately. Downstream racks
can remain inside pressurized tanks, eliminating their extraction hatches while
adding coolant plumbing, supports and regeneration hardware. Hot-pass thermal
access and coast conduction are distinct limits. The v1.0.2 integration now charges that hardware and reports its own cycle;
the earlier conceptual studies below are not the current release calculation.

The [coupled carried-state study](../investigations/fixed_stores/CARRIED.md) now
checks gas response, paid pumps, occupied volume and finite thermal recovery.
An [external reserve correction](../investigations/fixed_stores/CLOSURE.md)
now closes the faster-loop cycle at a conditional 358.26 days. Gas-side manifold
loss and mechanical qualification remain unresolved; no v1.1 release is declared.

## v2.0 concept boundary

**Paused at the owner’s request.** Resume with first-principles analytical work;
the saved orbital investigations remain evidence, not an implementation mandate.

The [central v2 publication draft](publication/V2_TETHER_CONCEPTS.md) starts from
a circular, tidally aligned trawler and distinguishes two release/capture routes:

- **Paired elliptical system:** one pass, followed by retrieval and exchange of
  batteries, product and thermal modules. No collector deployment is the design
  intent. The early 10–15-minute power-reconnection requirement is removed.
  A short pusher and long-stroke tether actuation prepare each orbit; a complete
  service-to-service controlled trajectory remains to be solved.
- **Circular station:** multiple collectors on multi-pass sorties. They retain
  autonomous power and deployable cooling equipment between encounters. Launch
  impulse may use pusher plus tether actuation rather than a long rigid track.

The [paired orbital investigation](../investigations/v2_reel_capture/README.md)
now includes late encounters and a distant, momentarily stationary lasso example.
Slower catches are available, but may require larger pre-release separation and
transverse velocity. A separate 10,000 km-apogee example now integrates a finite
pusher/drift/reel preparation and return. Its 101 m/s, 2 km-stroke pusher remains
a substantial unqualified hardware demand; this does not close the service cycle. No numerical v2 release or payoff is selected. The earlier
260 km /15-minute case remains a comparison, not the operational target.

The collector has no main propulsion. The mothership supplies external impulse
and energy; swaps and tethers do not make either free. The paired thermal and
battery inventories must cover the full disconnected interval, and regeneration
hardware plus spare modules belongs in the station budget. A velocity match
alone is neither position rendezvous nor a stationary relative equilibrium.

System payoff includes both craft, tether, capture/retrieval equipment, ballast,
power and propulsion. A diver-only or gas-only number is not comparable to the
integrated useful-liquid payoff. The [source handoff](V2_TETHER_HANDOFF.md) is an
attributed concept brief, not a solved flight sequence or implementation mandate.

## Development tracking

The sequence, dependencies, acceptance criteria and supporting specifications are
filed in the [GitHub issue queue](https://github.com/AlanCoding/atmo-scoops/issues).
Completed and ongoing development results are indexed in
[investigations](../investigations/README.md). These tasks do not change the
accepted v1.0.1 inputs or publication numbers.
