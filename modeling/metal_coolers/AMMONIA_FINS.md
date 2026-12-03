# Fixed downstream fins and ammonia recovery

**Architecture status:** `FinLoop.shared_radiator=True` puts the fin zones
on one deployed radiator assembly with the plant/vehicle zone. Physical areas
sum, deployment/stowage exposure is synchronized using the total area, and
existing circuit temperatures remain independent. This is not an assumption of
a common mixed fluid temperature or a new plant-side ammonia property model.
See [the shared replay](../../investigations/ammonia_fins/README.md).

This is an optional component of the **one-forward-cycle** transient model,
implemented in `atmo_scoops/transient/ammonia_fins.py`. It replaces extraction
and direct radiation for banks 2–5. Bank 1 remains deployable SiC. The frozen
v1.0.1 publication is not changed. See the [integrated investigation](../../investigations/ammonia_fins/README.md)
for inputs, allocation searches, full-cycle acceptance and payoff.

## Geometry and heat storage

The reference uses aluminum circular fins extending **120 mm beyond a 10 mm OD,
8 mm ID tube**, with four transverse tube rows. Gas travels approximately
parallel to the fin faces, across the tubes. Fin thickness stays at the existing
bank-specific plate thickness. Tube center spacing is 250 mm. Summed transverse
chord length is represented by `rows × frontal area / tube spacing`; this is a
homogenized bank, not an integer tube manufacturing drawing.

For aluminum mass M, density rho, thickness t, tube radius a, outer fin radius b:

```
N_fin = M / [rho pi (b² − a²) t]
fin axial pitch = total tube length / N_fin
bank flow depth = rows × 2b + inter-row clearances
```

Metal inventory, wetted area, pitch, tube length, blockage and displaced gas
volume therefore share one geometry. The bank must fit inside the chamber.
Extra front-stage depth reduces available receiver length. Tube bore, tube
walls, headers and supports displace gas. Receiver gas still includes the
length-charged transfer duct through the coast machinery bay.

Gas heat exchange retains the current **provisional stagger-equivalent gap**
model: thermal gap is fin pitch divided by row count, less thickness. Physical
channel spacing drives the plate-friction power surcharge. Four offset rows are
assumed to redistribute gas between passages; disk-edge bypass, maldistribution
and a measured finned-tube bank correlation are not resolved. This assumption is
inherited explicitly, not validated by introducing ammonia. Tubes add dilute
cylinder crossflow drag to the same power-only surcharge. Gas pressures are not
algebraically shifted by this surcharge.

## Fin and tube temperatures

Each bank has finite-volume radial solid cells, temperature-dependent aluminum
enthalpy, and cylindrical conductances `2 pi k t N / ln(r2/r1)`. Gas exchange is
distributed by cell surface area and local temperature. Its sum remains exactly
the gas-energy port used by the primary cycle. One bank-total energy already
exists in the primary state; only n−1 additional solid-cell energies are stored.
The final cell is recovered from that total, avoiding double-counted energy.

The root path includes radial resistance to the first cell, fin/tube joint,
tube wall and inside liquid film. The reference **50,000 W/m²/K joint
conductance is an engineering target for a bonded joint**, not a demonstrated
spacecraft assembly. Six radial cells are used for initial searches; a finer
radial replay checks sensitivity. Aluminum conductivity is the existing
150 W/m/K capability; variable alloy properties and aged joints require
component development.

The finite radial time scale matters even when ammonia stays cold. A lumped
fin temperature cannot establish either tip recovery or maximum material
exposure. Material acceptance uses the hottest cell, and recurrence checks
every cell rather than only the mean.

## Liquid loop and protection during the dive

Four separate circuits use liquid ammonia at a reference **5 MPa**, with 8 MPa
hardware rating. There is no refrigerating heat pump in this initial option.
The remote radiator loop is controlled near 300 K. Protective liquid circulation
continues during the dive; the **metal stores the heat pulse** while the loop
removes the part that can reach the tube by conduction. The model does not
assume empty pipes, tolerate untracked boiling, or discard hot coolant.

CoolProp ammonia supplies enthalpy, density, heat capacity, viscosity and thermal
conductivity over the liquid property range. Each bank tracks separate local
liquid/tube-wall and remote liquid/header/radiator energies. Their masses include
the fluid actually filling the hardware, even if additional reservoir inventory
optimizes to zero. Permanent coolant is charged to payoff mass. Liquid
enthalpy includes constant-pressure displacement work; the design assumes a
pressure compensator. Thermal expansion sets its stroke, and its reservoir and
pressure-shell mass/volume are counted. A constant-pressure compensator remains
a component capability, not a selected regulator design.

The 3 m/s nominal tube velocity implies parallel tube paths. Header velocity is
2 m/s. Darcy–Weisbach pressure drop includes straight branches, supply/return
headers and trunks, explicit minor-loss allowances, and **50 kPa for radiator
and manifolds**. This last allowance is provisional, not a calculated radiator
microchannel design. Laminar Nu=3.66 and f=64/Re join smoothly to Gnielinski and
smooth-pipe Darcy friction between Re=2,300 and 4,000. Installed pump power is
sized at both ends of the declared temperature range; actual pump electricity
and dissipation follow instantaneous fluid properties and mass flow.

The inside wall temperature, not only bulk coolant temperature, is checked
against 350 K and the saturation temperature at supply pressure minus the
calculated head, with 5 K subcooling margin. Excursions outside the property
table, inadequate pump rating or unreturned fluid energy reject a candidate.
No claim is made about boiling heat-transfer enhancement.

## Coast rejection and physical packages

Finite liquid-to-panel conductance and nonlinear radiation are in series.
Emission uses both physical faces, emissivity 0.85, view factor 0.7 and an
80 W/m² environmental heat-load allowance per emitting face. The radiator
thermostat ramps smoothly over 0.5 K above 300 K. Stored energy and panel
exposure evolve through the coast; radiation is not evaluated only at peak T.

In the selected v1.0.2 design, all four fin-loop zones and the plant zone occupy
**one shared radiator field**. Its deployment pays 250 m carrier clearance and
then sqrt(total physical area) unfolding at 10 m/s; the current 7,009.07 m²
field takes 33.37 s each way. No zone radiates during carrier travel.
Supply/return trunks are charged independently, with a 150 m one-way allowance.
The [current Blender handoff](../../docs/V1_0_2.md#blender-handoff) gives the
nonoverlapping endpoint coordinates and exact zone boundaries. Earlier separate
warm/cold radiator patches and 400/500 m carrier allowances belong to comparison
cases, not the selected scene or its timing.

Counted additions: fin/tube/header/support mass, pressurized trunks, liquid
inventory, compensation vessel, pump/drive, radiator panels and mechanisms,
folded panel volume and liquid/solid package volumes. Removed: downstream rack
extraction mass. Existing one-metre hatch buffers remain service/access
allowances, so deleting a moving rack does not silently reclaim all front
installation space. Package fit is necessary in addition to an aggregate
volume allowance; support deployment dynamics and fatigue remain unqualified.

## Allocation and recurrence

Four cheap, independent bank searches first propose metal inventory, radiator
area and extra coolant inventory. They integrate finite radial conduction,
liquid heat storage, pump heat and nonlinear radiation under frozen reference
heat loads plus 10%. A baseline gas-UA floor prevents that proposal model from
pretending less metal has unchanged gas-side performance. This is a sizing
contract, not a thermodynamic optimum theorem.

Those nominal mass/radiator allocations feed the coupled model. They multiply
the existing solid-inventory sizing coordinates; the receiver bank also follows
its geometrically derived frontal area, so its exact mass fraction can vary
slightly as receiver radius changes. No independent bank fractions are added
to the expensive search. The outer constrained
search can vary **total downstream metal** and **common radiator scale**,
separately from front SiC inventory, length, batch/perigee and reserve initial
conditions. The coupled gas solver updates gas temperatures, compressor work,
collection and storage pressures. Prescribed heat histories earn no final
payoff credit.

A static idle calculation includes the small local pump-heating offset in the
initial temperatures. It does not repeat an orbital simulation. Every candidate
still has one forward cycle. End-to-start recurrence limits are 0.5 K for every
radial solid cell and 0.1 K for both fluid inventories, in addition to all base
cycle closure, full-collection, mass/energy, power, pressure and packing gates.
Actual optimizer constraints leave small margins inside these tolerances.

## References and what they establish

- [CoolProp ammonia documentation](https://coolprop.org/fluid_properties/fluids/Ammonia.html):
  implemented real-fluid equation of state and transport references, including
  Gao et al. (2023), DOI 10.1063/5.0128269. This establishes fluid-property
  calculations, not compatibility or lifetime of an aluminum-ammonia circuit.
- [Argonne PARET/ANL manual](https://publications.anl.gov/anlpubs/2022/05/175506.pdf):
  engineering implementation of single-phase internal-convection correlations,
  including Gnielinski. This motivates the liquid-film correlation and regime
  checks; it does not validate gas-side disk-fin exchange.
- [NASA thermal-control technology overview](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/):
  pumped loops transport heat to radiators and require pumps, plumbing and
  rejection hardware. This supports the architecture, not the present mass
  capabilities, high pressure, carrier lengths or repeated deployment life.
- [Finite-fin investigation](../../investigations/fin_recovery/README.md):
  independent straight-strip and annular-fin calculations establish why a
  12 cm annular fin has a root bottleneck and a finite recovery time.
- [NASA heat-pipe design practice](https://llis.nasa.gov/lesson/698): records
  aluminum 6061/6063 ammonia-container compatibility and fabrication heritage.
  This supports the material pairing; it does not qualify our high-pressure
  pumped circuit, joints or thermal cycling.
- [NASA thermal-control corrosion study](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/19900011978.pdf):
  documents contamination-related corrosion in an ammonia/aluminum system.
  Fluid purity and fabrication cleanliness remain component requirements;
  chemical compatibility should not be inferred from thermal calculations alone.
- [Existing dilute-obstacle screen](../../investigations/fixed_stores/MANIFOLD_GAS.md):
  documents the small-cylinder gas-drag approximation and its continuum,
  Reynolds and Mach-number screens. The integrated report evaluates those
  screens at each bank's peak throughput; low-density residual tails are not
  claimed as a validated array-flow solution.
