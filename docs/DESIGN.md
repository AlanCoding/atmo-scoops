# Spacecraft design

The current architecture is **[v1.0.3: shared compressed-gas storage](V1_0_3.md)**,
retaining the 9 m × 540 m hull. Its main document owns the pressure calculations,
publication figure and [Blender handoff](V1_0_3.md#blender-handoff).
The architecture is accepted; its five-day shared-bank cycle has not yet been
integrated and optimized. [v1.0.2](V1_0_2.md) and the published
[v1.0.1](publication/V1_0_1.md) retain their own numerical evidence.

![Connected gas volumes and pressures](images/v1_0_3_volumes.svg)

## Purpose and gas path

The concept first appeared on AlanCoding's
[Atmospheric Scoop Divers page](https://alancoding.github.io/concepts/atmospheric-scoop-divers/).
This repository develops the engineering and numerical analysis: collect air
near perigee, remove encounter energy, accumulate it in a low-pressure receiver
and compress it into shared product/propellant storage during coast.

**Open mouth → shock/diffuser → front SiC cooler → four cooled compressor
blocks → central receiver and aft side tanks → coast compression → shared
high-pressure bank → delivery or thruster feed.**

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
to radiate during coast. The four higher-pressure banks use stationary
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
loads. In v1.0.3, product and propulsion draw on the **same high-pressure gas
bank**. A coast compressor fills it from the pressure-drooping receiver; a
forward regulator and hull-length feed trunk supply the aft thrusters. There
is no dedicated propellant tank and no product liquefaction plant.

The central receiver has a constant circular section. Parallel tanks flank its
aft portion at the same low pressure. The forward shared product/propellant
capsules are a separate pressure system. The initial illustration used 75 bar
full at 340 K, versus approximately 4.45 kPa in the collection receiver.
Storage pressure and dimensions remain open under the
[pressure–volume trade](V1_0_3.md#pressurevolume-trade-before-freezing-storage).
Five days of product
storage, not five orbits, sets the common-bank inventory. Waste heat still goes
to the shared radiator. The version document separates selected geometry,
calculated inventory pressures and inherited numerical evidence.

## Repeatability and accounting

Each candidate is one integrated orbit. An outer constrained solve enforces
receiver/reserve targets, species and energy conservation, thermal and electrical
recurrence, continuous thrust feed, material limits, near-complete collection and
physical packing. Initial cold inventory is not free energy. Older numerical
payoffs count useful **new liquid**. V1.0.3 delivers **compressed mixed gas**;
its product metric must be labeled accordingly. Initial propellant and recycled
coolant do not count as production. Five-day shared-bank thermal, electrical
and inventory recurrence remains to be demonstrated.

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
- [v2.0](V2_TETHER_HANDOFF.md) is **paused**. It separates a propulsion-free
  scoop from a tether mothership; future work should return to first-principles
  analysis. System payoff must include both craft and retrieval machinery.

Use the [version index](publication/README.md) for publication snapshots and
[modeling index](../modeling/README.md) for subsystem equations and references.
