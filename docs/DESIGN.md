# Spacecraft design

The current named reference is **[v1.0.2: 9 m diameter × 540 m length](V1_0_2.md)**.
Its main document contains the numerical source, component budgets, figures,
constraints and publication material. This page is the concise architecture
index. [v1.0.1](publication/V1_0_1.md) remains the frozen published 306.4-day
reference; version-specific dimensions and payoffs must not be mixed.
Scene construction starts from the [v1.0.2 Blender handoff](V1_0_2.md#blender-handoff),
including source identities, stowed packages and the three deployed systems.

![Three deployed surface systems at equal scale](images/v1_0_2_scale.svg)

## Purpose and gas path

The concept first appeared on AlanCoding's
[Atmospheric Scoop Divers page](https://alancoding.github.io/concepts/atmospheric-scoop-divers/).
This repository develops the engineering and numerical analysis: collect air
near perigee, remove encounter energy, store it aft and make useful cryogenic
liquids during coast, repeatedly using the same spacecraft.

**Open mouth → shock/diffuser → front SiC cooler → four cooled compressor
blocks → aft gas receiver → coast compression and liquefaction → liquid tanks.**

Five finite gas/cooler volumes are modeled. The fifth is the main receiver,
whose cooler densifies the accumulated gas. Dive compressors move gas out of the
front volume fast enough to prevent storage backpressure from stopping admission.
The [atmospheric-column analysis](../modeling/primary/ATMOSPHERIC_COLUMN.md)
explains why passive ram confinement alone needs an impractical storage depth;
its column examples are not dimensions of the current vehicle.

The [mouth-closure comparison](../investigations/mouth_closure/ANALYSIS.md)
supports omitting the door. The open-inlet model accounts for admission, reverse
leakage, compressor cutoff and residual gas loss. Near-complete collection must
be demonstrated by the forward cycle, not imposed by assuming an undersized
compressor always accepts the required flow.

## Heat, power and propulsion

The front SiC cooler absorbs the first pulse and deploys through the open mouth
to radiate during coast. In v1.0.2, the four higher-pressure banks use stationary
aluminum fins with ammonia channels. Metal stores the short pulse; finite
conduction and circulating fluid recover it over the coast. Protective dive
circulation keeps tubes and local ammonia colder than the hottest fins.
The [fin model](../modeling/metal_coolers/AMMONIA_FINS.md) accounts for thermal
inertia, radial conduction, fluid properties, pumps, pipes and displaced gas.

There are three deployed surface systems: **SiC, solar, one shared radiator**.
The radiator has partitioned thermal zones with one accounted physical area and
deployment schedule. Plant rejection and fin recovery do not have to operate at
the same temperature. No area is credited twice. The plant thermal circuit
remains less detailed than the explicit ammonia fin circuits.

Solar powers coast processing and battery recharge. The arrays pay travel at
10 m/s over two equivalent square-side lengths, with no generation during the
first length. Batteries power the intense finite-duration reboost and collection
loads. Atmospheric nitrogen/oxygen used for propulsion bypasses liquefaction.
The aft reserve connects to the main receiver through a valve, with **no separate
reserve-filling compressor**. Its inventory and pressure evolve through the burn
and refill interval; isolation prevents later liquefaction drawdown from draining it.

The condenser is the cold product heat exchanger; the refrigerator supplies its
cold sink. A coast compressor feeds processing from the pressure-drooping receiver.
Waste heat goes to the shared radiator. Gas vessels, liquid tanks, compressors,
thermal stores, batteries, power distribution and deployment hardware have
separate mass and volume entries in the version document.

## Repeatability and accounting

Each candidate is one integrated orbit. An outer constrained solve enforces
receiver/reserve targets, species and energy conservation, thermal and electrical
recurrence, continuous thrust feed, material limits, near-complete collection and
physical packing. Initial cold inventory is not free energy. All useful **new**
liquid counts; recycled coolant and initial propellant do not.

The target mission metric ends at circular apogee delivery. Current numerical
payoffs end in the **operating orbit** because export/return remains unmodeled.
Dry mass includes permanent working inventories and contingency. Numerical
convergence does not qualify inlet chemistry, turbomachinery, structures,
deployment or repeated-life hardware.

## Retained alternatives and future versions

- [LN₂ mixing](../investigations/incremental_mixing/ANALYSIS.md) remains supported
  for investigation. It can protect surfaces or alter inlet chemistry but adds
  gas inventory, compression and reliquefaction loads; it is not new product.
- [Cooling options](../investigations/cooling_options/README.md) compare solid
  storage, phase-change cores and pumped liquid without claiming universal
  superiority. [PCM materials](PHASE_CHANGE_COOLERS.md) and the
  [legacy liquid-loop model](../modeling/liquid_cooling/INTEGRATED_MODEL.md) are
  distinct from the current fixed-finned solid stores.
- [v1.1](V1_1_FIXED_THERMAL_STORES.md) retains the broader fixed-store research
  directions; downstream ammonia recovery has already moved into v1.0.2.
- [v2.0](V2_TETHER_HANDOFF.md) separates a propulsion-free scoop from a tether
  mothership. System payoff must include both craft and retrieval machinery.

Use the [version index](publication/README.md) for publication snapshots and
[modeling index](../modeling/README.md) for subsystem equations and references.
