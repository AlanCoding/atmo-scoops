# v1.0.4-candidate — Particulate quench and first-stage jet compression

**Investigation candidate, not an accepted replacement for [v1.0.3](V1_0_3.md).**
The objective is to reduce the mass of the lowest-pressure collection compressor
and its supporting cooling equipment. There are **two independently selectable
proposals**, not a single mandatory package. Neither has been integrated into
the numerical cycle, optimized, or credited with a new payoff.

The [supplied design handoff](design_sources/V1_0_4_CANDIDATE_HANDOFF.md) is
preserved verbatim as a source brief. Its numerical examples are screening
assumptions and estimates, not validated component performance. This document
sets the candidate boundary and the comparisons needed to evaluate it.

## A — Particulate quench

![Particle quench, momentum recovery and distributed powder storage](images/version_1_0_4_quench.svg)

[PNG](images/version_1_0_4_quench.png)

Inject cold refractory microparticles into the inlet. They absorb heat and
accelerate with the gas; a downstream mixture diffuser should recover momentum
before particles are intercepted. Distributed radial separator passages feed
recessed hot-powder pockets. During coast, recover, cool and redistribute the
powder. A stationary plate cooler follows bulk separation; conventional
compression resumes after adequate particle removal.

This replaces or supplements **front quench equipment**, not all downstream
cooling. Candidate materials are SiC, alumina and MgO; none is qualified here.
Particles avoid adding the large gaseous coolant inventory of the original
LN₂-mixing concept, but bring carried solid mass, occupied volume, injectors,
separators, recovery machinery and a heat-rejection load. The particle loop is
not free thermal capacity or a new source of product.

The handoff starts with 10–30 μm particles and 30 kg solids/kg new air, with
broader screens of 3–100 μm and 20–50 kg/kg. Its 10–30 m quench section is a
starting geometry. The supplied deceleration-distance estimates are **not**
complete quench lengths or proof that molecular dissociation is avoided.

At 30:1 loading, 97% bulk separation leaves **0.9 kg particles/kg new air**.
That is still a heavily contaminated stream. Without an ejector, secondary
clean-up must precede the first mechanical compressor. With an ejector, it may
follow that stage if particle-loaded ejector operation proves workable.
Neither axial nor centrifugal machinery receives an assumed erosion exemption.

## B — One distributed jet-compressor stage

![Pressure-fed ejector cells and motive-gas regeneration](images/version_1_0_4_jet.svg)

[PNG](images/version_1_0_4_jet.png)

A pressure-fed nozzle rack drives many parallel mixing passages and diffusers.
The receiving rack separates the suction and discharge plenums; it is an open
passage array, not a solid target plate. Test **zero or one** ejector stage,
nominally providing a 1.2–3 pressure ratio, followed by conventional cooled
compressors. Multistage ejector cascades are outside this candidate baseline.

The ejector can operate with a conventional front cooler and clean gas, without
particulate quenching. Its possible complementarity with proposal A is that a
nonrotating first stage might accept residual particles and defer final clean-up.
That tolerance, stable backpressure and achievable entrainment remain hypotheses.

The motive gas is drawn from paid high-pressure inventory and regenerated during
coast. Shared product/propellant storage may supply it, but the handoff's **10 bar,
600 K** motive condition is not the v1.0.3 example bank state. Regulation, heating
if needed, reservoir pressure droop and additional circulating inventory must be
accounted for before treating these as the same tank.

The key counterweight is downstream flow. For motive/new-air mass ratio
\(\mu\), a clean ideal-gas screening comparison gives

\[
\frac{\dot V_{\rm discharge}}{\dot V_{\rm suction}}
\simeq (1+\mu)\frac{T_d}{T_s}\frac{p_s}{p_d}.
\]

With \(\mu=1\), equal temperatures and 350→696 Pa, the ratio is **1.006**:
almost no reduction in volumetric throughput. The potential benefit is replacing
low-pressure rotating machinery with lighter stationary passages, not an
unearned reduction in downstream flow. Include motive recompression, storage,
thermal recovery and any startup inventory in the system comparison.

## Screening numbers and their provenance

These are **handoff reference conditions**, not values taken from the current
optimized craft. The 6 m diameter does not silently replace the 9 m v1.0.3 scale.

| Quantity | Handoff screen | Qualification |
|---|---:|---|
| Perigee / diameter | 85 km / 6 m | Separate screening case; area 28.3 m² |
| Encounter speed / duration | 7–8 km/s / 60–120 s | Time history not supplied |
| Peak incoming new-air rate | 1.75 kg/s | Not a constant full-pass rate |
| Bare-gas stagnation pressure | ~400 Pa | **Not** conventional dynamic pressure |
| Incident kinetic power at 7 km/s | 42.9 MW | \(\dot m v^2/2\); agrees with the rounded 43 MW |
| Initial powder temperature / loading | 300 K / 30 kg/kg | Material enthalpy model still required |
| Mixed equilibrium temperature | ~1,170 K | Handoff estimate; reacting, finite-rate flow not solved |
| Recovered mixture pressure | ~375 Pa | Optimistic estimate, not an accepted recovery coefficient |
| Equilibrium mixture sound speed | ~105 m/s | Handoff estimate; finite-slip acoustics not established |
| Peak powder rate | 52.5 kg/s | 30 × 1.75 kg/s |
| Powder for 120 s at peak | 6,300 kg | Rectangular peak-rate upper-envelope inventory |
| Retained powder at 97% / 1,600 kg/m³ | 6,111 kg / 3.82 m³ | Packed solids only; passages and receiving hardware add volume |
| Ejector suction / motive state | 350 Pa, 500 K / 10 bar, 600 K | Separate illustrative component calculation |
| Ejector motive ratio / discharge | 1 kg/kg / ~696 Pa | Not a demonstrated performance map |
| Ejector cells / mixing length | 100–400 / 2–5 m | Initial geometry allowance |

At the stated area, rate and 7 km/s speed, incident momentum flux is
\(\dot m v/A\approx433\) Pa and conventional dynamic pressure is about **216 Pa**.
Thus the rounded 400 Pa must stay labeled stagnation pressure. This consistency
check does not establish inlet pressure recovery.

## Evaluation sequence and independent choices

Keep v1.0.3 as the comparison architecture. Evaluate four cases at matched new-air
collection, orbit and delivery inventory: neither proposal; particles only;
ejector only; both. Use the same accounting for skin friction, propulsion,
packing and coast recovery. Do not combine the smaller handoff craft with the
larger reference's subsystem masses.

1. **Quench screen:** particle enthalpy, finite gas/solid heat transfer, slip,
   dissociation/recombination and material exposure. Check pressure recovery with
   gas and particle momentum, including injection and wall forces.
2. **Separation screen:** pressure loss, particle-size-dependent capture,
   rebound/re-entrainment, scavenge recovery and mechanical powder retention in
   microgravity. Count distributed pockets as hot storage during the pass.
3. **Ejector screen:** map entrainment and discharge pressure across the pass,
   including motive-reservoir drawdown, mixing losses and particle loading.
   Size passages from actual flow, not just achieved pressure ratio.
4. **Cycle comparison:** add powder and motive-gas regeneration during coast,
   resize downstream machinery and power equipment, and then compare total dry
   mass and net new gas delivered. No optimizer integration until these screens
   give usable, bounded component models.

| Choice group | Candidate independent inputs | Required outputs/constraints |
|---|---|---|
| Architecture | Particles on/off; ejector on/off | Four comparable system cases |
| Powder | Material, diameter, loading, starting temperature | Heat capacity, phase temperatures, makeup losses |
| Inlet | Quench/diffuser length, flow area | Finite relaxation, pressure recovery, volume |
| Separator | Open area, turning geometry, recovery target, scavenge fraction | Losses, pocket capacity, final contamination |
| Plate cooler | Spacing, length, thermal inventory | Actual heat transfer and pressure loss |
| Ejector | Cell geometry/count, motive pressure/state and flow schedule | Entrainment/backpressure map, downstream mass flow |
| System | Length, receiver pressure, collection density/orbit, recovery capability | Complete collection target, packing, thermal/inventory closure |

Pressure ratio, entrainment and geometry cannot all be independently prescribed
without a component relation. Likewise, the handoff's claimed plate-spacing
scaling is a hypothesis to rederive with explicit held-fixed area, plate count,
flow and thermal inventory; it is not a new heat-transfer law in the model.

## Accounting and acceptance boundary

- Track new atmosphere, circulating motive gas and solid coolant separately.
  Neither recycled motive gas nor powder counts as newly collected product.
- Powder intercepted by the craft still transfers momentum to it. Cooling and
  internal pressure recovery do not erase the reboost impulse.
- Include total powder inventory, distributed receiving pockets, injectors,
  separation, coast transport, coolant recovery and hardware structure in mass
  and volume. The small solid volume fraction in flight is not packed storage.
- Track motive gas drawn and regenerated, any scavenged air recovered or lost,
  and solids lost to exhaust or deposition. Recovery fractions are not free
  coefficients selected solely for attractive payoff.
- Check first-stage mass savings against **all** added mass and power hardware.
  Payoff uses net new product, with orbit and delivery boundary stated. The
  existing useful-liquid payoffs are not automatically comparable to gas output.

No physical design or Blender scene is changed by opening this candidate. If one
proposal fails the system comparison, retain the other independently if useful.
The two focused figures above are functional schematics, not scaled hardware.
Rebuild them with `.venv/bin/python illustration/version_changes/draw.py`.
