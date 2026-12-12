# Particulate Quench Scoop and Distributed First-Stage Jet Compressor — Design Handoff

## Overview

This design iteration introduces two independently usable technologies intended to address the dominant mass and engineering problems of an elliptical-orbit atmospheric scoop:

- **Particulate quenching:** Replace stationary heat exchangers in the hypersonic intake with injected, pre-cooled refractory microparticles that absorb the incoming atmospheric kinetic energy.
- **Distributed first-stage jet compression:** Optionally replace the lowest-pressure mechanical compressor stage with an array of passive ejectors supplied by an onboard high-pressure gas reservoir.

Neither technology is intended to completely replace conventional cooling or compression machinery. Instead, each addresses a specific operating regime in which conventional machinery performs poorly. The design should transition back to conventional stationary heat exchangers and mechanical compressors as soon as practical.

The ultimate objective is to reduce collection-phase spacecraft mass, particularly the mass of the first-stage compressor, while retaining economically useful atmospheric collection rates.

## 1. Reference operating conditions

| Parameter | Reference value |
|---|---:|
| Perigee altitude | 85 km |
| Atmospheric encounter velocity | 7–8 km/s |
| Spacecraft diameter | 6 m |
| Frontal collection area | 28.3 m² |
| Nominal bare-gas stagnation pressure | 400 Pa |
| Collection duration | 60–120 seconds |
| Reference peak atmospheric collection rate | 1.75 kg/s |
| Peak incident kinetic power at 7 km/s | 43 MW |
| Initial coolant temperature | 300 K |

The 400 Pa reference here denotes approximate stagnation pressure, not conventional dynamic pressure. The distinction must be maintained in subsequent modeling.

Spacecraft length should be treated as an independent optimization variable. Increasing length is potentially much less costly than increasing frontal area, which directly increases exposure to atmospheric drag. Additional length provides opportunities for larger coolant particles, longer relaxation distances, greater internal processing area, and less restrictive heat exchangers.

## 2. Particulate quench

Instead of forcing incoming hypersonic air through stationary metal cooling structures, inject pre-cooled solid particles directly into the flow.

The particles provide distributed heat-transfer surfaces while being free to accelerate with the gas. Incoming atmospheric molecules transfer both energy and momentum to the particles. The resulting gas-solid mixture has high thermal capacity, high inertial density, and negligible solid volume fraction.

Potential coolant materials include silicon carbide, alumina, magnesium oxide, and other refractory materials selected for specific heat, density, chemical stability, and resistance to atomic oxygen.

The initial reference coolant loading is 30 kg of solid coolant per kilogram of collected atmosphere. This produces an idealized equilibrium stagnation temperature of approximately 1,170 K at 7 km/s.

Coolant loading should remain an optimization variable, initially explored over approximately 20–50 kg/kg.

### Particle size

Earlier iterations emphasized nanoparticles because of their ability to intercept atmospheric molecules before gas-phase dissociation occurs. However, this introduces significant problems with powder cohesion, injection, and separation.

The revised baseline favors larger microparticles, exploiting the substantial available spacecraft run-length.

| Particle diameter | Approximate distance to decelerate gas to 1 km/s |
|---|---:|
| 100 nm | 3 cm |
| 1 μm | 30 cm |
| 3 μm | 90 cm |
| 10 μm | 3 m |
| 30 μm | 9 m |
| 100 μm | 30 m |

These are screening estimates from a simplified pressureless momentum-transfer model, not complete quench lengths.

The preferred initial design range is **10–30 μm**, with a broader optimization range of 3–100 μm and a nominal quench section length of 10–30 m.

Larger particles may allow substantial transient molecular dissociation. This is an accepted possibility rather than an automatic design failure, provided the resulting chemical interactions and recombination energy can be accommodated.

A bimodal particle distribution remains an optional variation, with fine particles providing rapid initial energy accommodation and larger particles providing bulk thermal capacity and easier separation.

Particle injection may use a small amount of high-pressure carrier gas. Carrier gas consumption, injection momentum, powder dispersion, and cross-sectional coverage must be included in the model.

## 3. Gas-particle diffusion and pressure recovery

Do not mechanically intercept the particles immediately after the quench.

A substantial fraction of the original atmospheric momentum is temporarily carried by the moving solids. Premature interception transfers this momentum directly to the spacecraft structure rather than recovering it as gas pressure.

Instead, provide sufficient downstream run-length and appropriate flow geometry to decelerate the gas-solid mixture aerodynamically.

As the gas decelerates under a pressure gradient, the particles temporarily outrun it and transfer momentum back into the gas through drag.

The governing momentum accounting includes both phases:

\[
p+\rho_g u_g^2+\rho_d u_d^2
\]

In a constant-area, frictionless section with no additional momentum injection, this quantity is conserved.

An idealized equilibrium mixture model suggests that approximately 375 Pa of stagnation pressure could be recovered from a reference 400 Pa bare-gas stagnation condition at 30:1 coolant loading. This is an optimistic reference value, not an established pressure recovery efficiency.

The mixture must be modeled using its effective acoustic properties. At 30:1 particle loading, its equilibrium speed of sound is approximately 105 m/s at 1,170 K, substantially below that of ordinary air.

The diffuser must accommodate possible mixture choking, compression fronts, finite particle relaxation, and the transition to subsonic mixture flow.

## 4. Distributed inertial bulk particle separator

The primary separation stage should remove most, but not necessarily all, of the coolant particles before further cooling and compression.

The reference separator uses inertial deflection through louvers or curved flow passages. The gas changes direction sharply while larger particles continue approximately along their original trajectories into recessed receiving chambers.

### Geometry

Use a longitudinal distribution plenum feeding many parallel radial separation modules arranged along the spacecraft.

This exploits internal cylindrical surface area rather than being restricted to the frontal intake area.

For a processing section with radius 2.5 m and length 10 m:

- Cylindrical processing surface: 157 m².
- At 50% usable open area: approximately 79 m².
- Reference separator velocity: approximately 20 m/s.

The gas turning radius can initially be set to approximately 5 cm.

Under the reference low-pressure conditions, 10–30 μm particles have estimated Stokes numbers substantially greater than unity for this geometry, making inertial separation promising.

Low gas density is beneficial for inertial separation because the particles are less tightly coupled to the gas.

### Powder collection and retention

The preferred collection mechanism is a recessed powder receiving chamber directly behind each inertial separation passage.

Each receiving chamber should include:

- Angled refractory impact surfaces to dissipate particle kinetic energy.
- Internal baffles, lips, or recessed pockets to inhibit rebound and re-entrainment.
- A separate gas-return pathway that avoids forcing gas through the accumulated powder bed.
- Mechanical shutters or isolation mechanisms to retain the powder after collection.

Importantly, the receiving chambers should also serve as temporary hot coolant storage.

There is no requirement to transport all the separated powder to a centralized reservoir during the short perigee window. Powder can remain in distributed storage chambers until the spacecraft exits the atmosphere, after which slower machinery can recover, cool, and redistribute it.

At the reference conditions:

| Parameter | Value |
|---|---:|
| Peak powder throughput | 52.5 kg/s |
| Powder inventory for 120 seconds | 6,300 kg |
| Captured powder at 97% removal | 6,111 kg |
| Assumed packed powder density | 1,600 kg/m³ |
| Required packed storage volume | 3.82 m³ |

For example, 40 distributed receiving chambers would each require approximately 96 liters of packed powder capacity, plus allowance for incomplete packing, internal structures, and gas-return space.

### Optional scavenge flow

A small fraction of the gas may deliberately accompany the particles into the receiving chambers.

Explore scavenge fractions of 0–10%, with subsequent recovery of the scavenge gas into the main compressor suction stream.

The scavenge flow assists retention and directional transport but should not be responsible for accelerating the entire powder mass from rest.

### Alternative retention mechanisms

If stationary receiving chambers cannot reliably retain powder in microgravity, investigate low-speed rotating receivers that provide centrifugal acceleration.

A receiver with a 0.5 m radius rotating at 60–100 rpm produces approximately 2–5.6 g at its outer wall.

Magnetic separation is an optional alternative but should not be a baseline requirement. Common ferromagnetic materials lose their strong magnetic properties at temperatures below the expected initial separation temperature, and imposing magnetic material requirements could compromise coolant selection.

### Incomplete removal

The primary separator should be optimized for total system mass rather than maximum separation efficiency.

| Removal efficiency | Remaining loading from an initial 30:1 |
|---|---:|
| 90% | 3:1 |
| 95% | 1.5:1 |
| 96.7% | 1:1 |
| 99% | 0.3:1 |
| 99.9% | 0.03:1 |

The baseline target is 90–97% removal.

This leaves significant particulate contamination by conventional industrial standards but eliminates most of the excess mixture inertia. Residual particles can pass through the optional jet compressor and be removed later.

## 5. Conventional stationary plate cooling

Following bulk particle removal, introduce conventional stationary parallel-plate heat exchangers.

The particulate quench has already removed the extreme hypersonic heating problem. At this point, ordinary convective heat transfer becomes considerably more practical.

The preferred arrangement uses pre-cooled plates connected to a coolant loop or thermal storage system. Cooling to approximately 300–500 K should be investigated before the first compressor.

Plate spacing, open flow area, plate length, thermal storage mass, and allowable pressure loss are optimization variables.

Additional spacecraft length permits wider plate spacing. In the ideal fully developed laminar parallel-plate model, increasing plate spacing while proportionally increasing heat-exchanger length squared maintains approximately the same cooling performance and friction pressure loss.

Residual particles may contribute additional thermal capacity but also introduce thermal relaxation, deposition, and erosion considerations.

Cryogenic cooling is an optional variation, not a baseline requirement.

## 6. Optional distributed first-stage jet compressor

The revised design explicitly walks back the earlier proposal for multistage jet compression.

Use **zero or one jet-compressor stage**, followed by conventional mechanical compressors once the remaining particles have been removed.

The jet compressor should provide a modest pressure increase, nominally 1.2–3 times suction pressure.

Its principal advantages are:

- Elimination of rotating high-speed machinery at the lowest-pressure stage.
- Tolerance of residual particulate contamination.
- Ability to operate using previously stored high-pressure motive gas.
- Relatively passive and potentially lightweight construction.

The motive gas should not be responsible for primary atmospheric cooling.

### Physical geometry

The ejector is distributed across the spacecraft cross-section rather than constructed as a single large central ejector.

The preferred physical arrangement consists of two racks:

**Rack 1 — Motive gas distribution**

High-pressure gas supply pipes or streamlined hollow struts span the flow area. Numerous converging-diverging nozzles are integrated into their downstream-facing surfaces.

The supply struts should occupy as little of the suction flow area as practical.

**Rack 2 — Receiving and mixing passages**

A downstream array of shaped receiving passages collects the motive jets and entrained atmospheric gas.

Each passage consists of:

1. A rounded or bellmouth entrance that collects the motive jet and surrounding suction flow.
2. A confined, approximately constant-area mixing section in which momentum is transferred between the streams.
3. A gradually expanding diffuser that recovers static pressure from the mixed subsonic flow.
4. An outlet into a common higher-pressure discharge plenum.

The downstream rack is effectively a shaped, open honeycomb baffle. It is not a solid impingement plate.

The receiving passages should provide a sealed flow boundary between the suction and discharge plenums, preventing unrestricted bypass around the ejector array.

Both circular ejector cells and elongated slot ejectors should be considered. Slot ejectors could be manufactured from parallel pressure-fed struts and shaped stationary plates.

Individual diffusers may expand downstream even though their combined flow area is substantially smaller than the original spacecraft frontal area.

### Reference ejector configuration

An illustrative idealized calculation used:

| Parameter | Value |
|---|---:|
| Suction pressure | 350 Pa |
| Suction temperature | 500 K |
| Remaining particle loading | 1:1 |
| Motive reservoir pressure | 10 bar |
| Motive reservoir temperature | 600 K |
| Motive-to-collected gas mass ratio | 1:1 |
| Number of parallel ejectors | 100 |
| Individual nozzle throat diameter | 3.7 mm |
| Individual nozzle exit diameter | 39 mm |
| Individual mixing tube diameter | 24 cm |
| Individual diffuser outlet diameter | 31 cm |
| Combined mixing area | 4.48 m² |
| Combined diffuser outlet area | 7.48 m² |
| Estimated discharge pressure | 696 Pa |

A diffuser half-angle of approximately 3 degrees gives a diffuser length of approximately 67 cm. An initial mixing section length allowance of 2–5 m is proposed pending better modeling.

Explore approximately 100–400 parallel ejectors or an equivalent slot-ejector arrangement.

These dimensions and pressures are illustrative outputs of an idealized one-dimensional model. They do not establish actual ejector efficiency, stable discharge backpressure, or the required mixing length.

### Motive gas accounting

Jet compression must not be evaluated solely on the achieved pressure ratio.

Every kilogram of motive gas introduced must also be cooled, stored, and ultimately recompressed.

For example, approximately doubling the pressure while doubling the gas mass does not meaningfully reduce volumetric throughput at equal temperature.

The optimizer must account for:

- High-pressure motive gas reservoir mass and volume.
- Motive gas consumption during collection.
- Increased downstream gas mass flow.
- Increased downstream compression energy.
- Recompression of the motive gas between perigee passes.
- Benefits of higher-density secondary particle removal.
- Any reduction in mechanical compressor mass.

The ejector should be eliminated from the design if these costs outweigh the benefits.

Multistage ejector cascades are excluded from the baseline because motive gas accumulation can negate the storage-volume benefits of compression.

## 7. Secondary separation and conventional compression

Following the optional ejector, perform additional particle separation and cooling.

The higher-pressure gas may permit more compact filtration equipment, although higher density also reduces particle inertial decoupling. The optimal distribution of separation effort between the first and second separators remains an open question.

Residual particulate concentrations must be reduced to levels compatible with conventional high-speed machinery.

Both axial and centrifugal compressors are susceptible to particle erosion. Centrifugal compressors should not be assumed to tolerate substantial solid loading simply because of their different geometry.

Once sufficient particle removal has occurred, use conventional mechanical compressors with ordinary interstage cooling to reach the intermediate storage pressure.

Final high-pressure compression, gas processing, and coolant recovery can occur outside the atmospheric collection phase.

## 8. Complete reference architecture

1. Hypersonic atmospheric intake.
2. Injection of pre-cooled refractory microparticles.
3. Extended gas-particle quench and thermal relaxation section.
4. Mixture diffuser for recovery of particle momentum as gas pressure.
5. Distributed radial inertial bulk separation.
6. Temporary hot powder storage in the receiving chambers.
7. Conventional stationary plate cooling.
8. Optional single-stage distributed jet compressor.
9. Secondary particle removal and cooling.
10. Conventional mechanical compression.
11. Intermediate-pressure atmospheric gas storage.
12. Post-perigee powder recovery, coolant cooling, motive gas regeneration, and final gas processing.

## 9. Optimization priorities and unresolved physics

The objective should be minimum total system mass for a specified atmospheric collection capability, followed by evaluation of energy consumption and economic mass payoff.

The following variables should be explicitly coupled in the optimizer:

- Particle diameter and coolant material.
- Coolant-to-atmosphere mass ratio.
- Spacecraft length and internal processing geometry.
- Quench and diffuser run-length.
- First-stage particle removal efficiency.
- Separator pressure losses and scavenge fraction.
- Plate heat-exchanger cooling temperature and pressure losses.
- Presence or absence of the jet compressor.
- Ejector compression ratio and motive gas consumption.
- Secondary particle removal requirements.
- Mechanical compressor mass and energy requirements.
- Intermediate storage pressure.
- Thermal storage and post-perigee heat rejection requirements.

The highest-priority unresolved engineering questions are:

1. **Quench chemistry:** Determine transient dissociation, recombination, surface reactions, particle heating, and coolant degradation.
2. **Pressure recovery:** Establish achievable stagnation pressure using a coupled compressible two-phase flow model with finite particle slip.
3. **Rapid powder separation:** Establish actual removal efficiency, pressure loss, powder retention, and re-entrainment under exceptionally high solids loading.
4. **Ejector performance:** Establish stable entrainment, mixing, and pressure recovery with partially particle-loaded gas.
5. **System mass trade:** Determine whether partial separation plus an ejector is superior to more complete separation followed directly by a mechanical compressor.

The previous numerical analyses should be treated as engineering screening calculations rather than validated component performance. In particular, the assumed separator efficiencies, ideal stagnation pressure recovery, plate heat-transfer performance, and ejector discharge pressures require independent verification.

The particulate quench and distributed ejector must remain independently selectable design components. Neither should be artificially retained if the optimizer finds that the other can deliver the desired system-level improvement without it.