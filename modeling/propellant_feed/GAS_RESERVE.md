# Mixed-gas propellant reserve

The accepted v1.0.2 uses the [low-pressure valve reserve](VALVE_RESERVE.md).
The optional `design.propellant_storage = "gas"` branch adds a coast booster
and compact pressure vessels. The [v1.0.3 investigation](../../investigations/storage_v1_0_3/README.md)
compares that branch without changing the accepted release configuration.

## Physical flow path

Aft receiver → three-block coast compressor/intercooler → branch:

- Product: separation/refrigeration → liquid product tanks.
- Propellant: booster and aftercooler → spherical gas reserve → regulated feed
  to electric thrusters during the next pass.

The gas reserve replenishes before the product branch takes remaining processing
capacity. Receiver gas, reserve gas, liquefaction, battery charge, metal/fin
recovery and the warm radiator all evolve in the same forward cycle. Reserve
blowdown and refill have finite heat transfer; neither temperature nor source
pressure is prescribed constant. Power and inlet volumetric flow limit the
compressors, including startup inertia. Real-mixture isentropic work and finite
efficiency determine their work.

A 1 bar minimum feed pressure and 5 kg/s feed limit are capability assumptions,
not measured requirements of a qualified air-propellant thruster. Minimum feed
pressure must be distinguished from nominal storage pressure. Initial propellant
and protected residual gas do not count as new product. Each reserve species
must return within 0.1 kg and internal energy within 1 MJ, alongside the other
cycle gates. Only the increase in liquid inventory counts as product for this
reserve-only conversion; subtracting propellant again would double count it.

## Compact packing with fixed ammonia fins

The explicitly packed gas option retains the full-bore coast machinery bay and
puts intact reserve spheres in an axial bay at the rear. Each sphere occupies
its outer diameter plus 0.2 m clearance. Sphere wall volume is counted once;
service equipment remains in the annulus. The remaining hull length becomes the
main receiver. Its radius is reduced by the actual declared equipment allowance.
A discrete package check remains necessary: adequate total annular volume does
not prove the annulus is wide enough for folded modules.

The ammonia-fin extension accepts this layout. Pressure-vessel bookkeeping
counts the high-pressure sphere in the reserve hardware, without counting it
again as a low-pressure receiver shell. Fixed fins, coolant displacement,
folded solar/radiator packages, compressor modules and their dedicated axial bay
remain charged. The new layout does not establish a new center of mass,
deployment mechanism or Blender handoff.

For this branch the main receiver pressure is a simulation output. It retains
its structural pressure limit and effectively complete incident-capture gate.
The old valve reserve's specific receiver-filling-pressure equality does not
apply after that valve and its large low-pressure compartment have been
removed. This does not authorize spill or borrowing next cycle's propellant.

## Optional real-gas reserve state

`design.gas_eos = "HEOS_table"` selects frozen N₂/O₂/Ar at the reference mass
fractions 0.755/0.232/0.013. The default ideal-mixture state preserves existing
reproductions. The new table uses CoolProp HEOS on 161 density values from
0.0001 to 80 kg/m³ and 311 temperatures from 180 to 800 K. Table-domain and
composition departures are rejected rather than extrapolated.

Internal energy and pressure are interpolated; the conserved tank energy
inverts the same monotonic internal-energy curve. Absolute enthalpy is aligned
to the primary model at 1 bar and 340 K. Every reserve enthalpy port uses
`h = u + p/rho` from this state, including aftercooled fill and thruster
withdrawal. Finite jacket heat enters/leaves the common warm store with the
opposite sign. This avoids a free energy jump between different property
reference conventions. Direct HEOS comparisons and enthalpy-identity tests
check the table independently of a full-cycle payoff result.

The real-gas option also uses the exact spherical Lamé hoop-stress relation,
with 1.5 proof factor, 150 MPa allowable, aluminum density 2,700 kg/m³ and the
existing 1.5 shell/support multiplier. These are conditional construction
capabilities, not fatigue, oxygen compatibility or flight qualification. The
old ideal-state option retains its original thin-wall sizing for reproduction.

LN₂ mixing remains supported by the general model, but this fixed-composition
reserve table cannot represent a different mixture. That case needs a
composition-aware extension or the existing separate property treatment; it
must not silently reuse the fixed-air table.

## Evidence and limits

[CoolProp's mixture documentation](https://coolprop.org/fluid_properties/Mixtures.html)
establishes the HEOS property framework, not compressor performance.
[ESA's air-breathing electric-thruster demonstration](https://www.esa.int/articles/world-first-firing-of-air-breathing-electric-thruster)
establishes that nitrogen/oxygen gas can be ionized and accelerated: liquid feed
is not intrinsically necessary. [NewOrbit's IEPC 2024 paper](https://electricrocket.org/IEPC_2024/385.pdf)
is a comparable mixed-air propulsion development. Neither establishes this
model's 60% efficiency, enormous power, lifetime or unchanged Isp with argon.
Those remain the same explicit capabilities in the reserve comparisons.
