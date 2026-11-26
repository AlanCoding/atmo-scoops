# A warm radiator with water, metal and expansion volume carried through the orbit

The finite radiator can approach a repeatable thermal cycle under the saved
**247.8 GJ/orbit warm load**. Five explicitly carried passes reach a peak store
water temperature of **435.14 K** on the 8 × 6 mesh, or **434.57 K** on the
16 × 12 mesh. Pumping costs approximately **1.37 GJ/orbit**, and the final pass's
largest endpoint temperature change is below **0.008 K**. This is a component
calculation with prescribed load, not a new coupled spacecraft or payoff.

The result includes a real correction: **3 MPa is insufficient** once pump head
is added to thermodynamic pressure. The illustrated **3.5 MPa** version has
about **0.29–0.30 MPa margin**. Stronger store and header walls are charged in
mass and volume. No pressure limit has been silently raised at fixed hardware.

![Finite warm-loop temperatures, pressure and carried recovery](transient_radiator.svg)

This is the warm rejection system serving compressor, battery, propulsion and
cryogenic losses. It is separate from the proposed v1.1 coolant channels inside
the gas-cooling racks. It uses the saved [real-water store case](WATER_STORE.md)
and the [tube-and-fin radiator geometry](RADIATOR.md). The published v1.0.1 and
current primary cycle have not been replaced by this imposed-load experiment.

## Specified hardware and inventories

The physical radiator remains **35,906 m²**, with **71,812 m² of emitting faces**:
17,953 parallel branches, each 20 m long, with 10 mm internal diameter, 0.5 mm
stainless wall, 100 mm transverse pitch and 0.3 mm aluminum fins. Flow is
900 kg/s. The 200 m equivalent supply/return headers have 0.5 m internal
bores. Radiator emissivity/view factors remain 0.85/0.8; absorbed environmental
flux is 80 W/m² per face. These declared component choices are not optimized.

The store contains **222.574 t of water** initially. Tubes and headers add
**66.146 t**, explicitly counted once. A separated nitrogen inventory of
**2.993 t** supports the expansion space. Initial common temperature/pressure
are 340 K / 2 MPa, with 40% gas volume in the store. This deliberately differs
from the earlier isolated store's 1 MPa / 20% configuration: the complete loop
adds liquid expansion and hydraulic head. The larger accumulator and higher
rating have corresponding geometry and mass.

| Installed component | Mass, t |
|---|---:|
| Store water | 222.574 |
| Nitrogen precharge | 2.993 |
| Store pressure skins | 168.356 |
| Store supports/diaphragm allowance | 33.671 |
| Radiator aluminum fins | 29.084 |
| Radiator stainless branch tubes | 47.555 |
| Radiator pressure-rated headers | 20.350 |
| Water in radiator/headers | 66.146 |
| Pump/motor at 500 W/kg | 0.455 |
| Radiator supports/deployment allowance | 71.812 |
| **Total before system contingency** | **662.996** |

The 64 ideal spherical store modules have 2.284 m outside diameter and 20.35 mm
pressure skins. Their cubic envelopes occupy **762.70 m³**; radiator stacks
occupy **764.80 m³**, and header cylinders **41.80 m³**. The subtotal is
**1,569.31 m³**, before pump connections and global clearances. Pressure skins
use the same ideal thick-sphere/thick-cylinder stress rules and declared
100 MPa allowable as the preceding studies. Supports and repeated deployment
remain allowances, not qualified mechanisms.

The preceding water-store/ideal-radiator allowance was approximately 711 t and
1,286 m³. Thus the explicit component is about **48 t lighter but 283 m³ larger**
under these assumptions. The receiver must surrender that extra volume in a
coupled run. It would be incorrect to turn the lower component mass directly
into a spacecraft payoff improvement. Pump power, changed warm temperatures,
cryogenic work, reserve closure and actual folding all remain coupled costs.

## Energy and mass equations

The network contains the store, supply header, axial radiator water cells and
return header. Each axial radiator cell also has a finite tube/root temperature
and a transverse fin temperature field. Water and nitrogen properties use
bounded HEOS tables; derivatives come from the same interpolants as density and
internal energy. The official property references are the
[water IAPWS formulation and transport equations](https://coolprop.org/fluid_properties/fluids/Water.html#references)
and the [nitrogen equation of state](https://coolprop.org/fluid_properties/fluids/Nitrogen.html#references).
The installed library version is recorded with the evidence.

Water mass in a rigid branch cell is `m_i = rho(T_i,P) V_i`, not a permanently
fixed mass at changing density. The store's water volume is instead

```
V_water,store = V_store − m_N2 / rho_N2(T_store,P)
```

The nitrogen remains separated. Its internal energy and the store shell's
thermal capacity are included in that store node. Each finite control volume
obeys

```
dm_i/dt = mdot_in,i − mdot_out,i
dU_i/dt = mdot_in,i h_upstream − mdot_out,i h_i + Q_i
sum_i dm_i/dt = 0
```

The pump fixes circulation entering the store. Subsequent flow changes by the
amount accumulating in each preceding volume. Substituting those continuity
relations into energy conservation gives a small linear system for every
`dT_i/dt` and the common `dP/dt`. Total water mass remains fixed, while the
nitrogen-backed diaphragm accommodates expansion. There is no constant-pressure
infinite reservoir, free additional water, or temperature reset.

Fluid-film, tube-wall and bond resistances connect water to the finite root.
Lateral metal conduction connects the root and fin cells. Each cell radiates
its own `epsilon F sigma T^4`; its energy changes according to its finite heat
capacity. The film and smooth-tube resistance correlations, geometry and source
boundaries are those in the [steady component dossier](RADIATOR.md). The transient
version omits the small wall-Prandtl correction rather than iterating a
memoryless wall temperature; the earlier reference correction was approximately
0.9995. Aluminum/stainless heat capacities are declared 900/500 J/(kg K).

Pump electricity is added once to the thermal balance. The **0.228 MW** peak
requirement includes branch friction, headers and the declared minor-loss sum.
It is recorded as an external electrical demand here; the spacecraft battery
and array have not yet been resized to supply it.

The common pressure is a thermodynamic approximation, not a claim that a pumped
loop has no pressure gradients. The full calculated head is separately checked
against rating and boiling margins. At the fifth refined pass it is at most
0.161 MPa. Evaluating HEOS at `P ± head` changes water density by at most
**0.0106%** and cp by **0.0133%** over the sampled range. Header Mach number is
below **0.0035**. These bounds support a slow thermal network with paid hydraulic
losses; it does not resolve acoustic waves, water hammer or manifold maldistribution.

## Prescribed load and explicit carried passes

The forcing is reconstructed from the saved cycle's water-store internal-energy
change plus its original radiated heat. A cumulative-heat interpolation preserves
the source integral, and its derivative supplies the component's thermal load.
That saved gas, cryogenic and electrical load history is held fixed: this is
not the primary simulation responding to the new temperatures.

The radiator follows the saved safe-altitude deployment schedule, with deployment
time at least `sqrt(area)/10 m/s`. Circulation continues while stowed, allowing
folded water and metal to absorb heat. No space radiation is credited while
stowed. The demonstrated cases use **no additional thermal shutter control**.
The script retains a separately labeled, unsized shutter option for later tests;
it is not credited in these results.

| Explicit pass | Peak store, K: 8 × 6 | Largest temperature endpoint change, K | Peak store, K: 16 × 12 |
|---|---:|---:|---:|
| 1 | 429.209 | 14.531 | 428.930 |
| 2 | 434.100 | 1.550 | 433.587 |
| 3 | 434.962 | 0.271 | 434.400 |
| 4 | 435.112 | 0.0472 | 434.540 |
| 5 | 435.138 | 0.00782 | 434.565 |

Each row is a new forward integration initialized from the preceding row's
**entire** final temperature/pressure state. The calculation does not quietly
iterate a candidate inside an optimizer. The first cold pass is not treated as
a repeating-cycle result. By the fifth refined pass, minimum water temperature
is 333.75 K, peak common pressure is 3.0409 MPa, conservative boiling margin is
1.816 MPa, and rated-pressure margin including pump head is 0.298 MPa.

The fifth pass emits 249.16 GJ, including about 1.368 GJ of paid pumping. It
still gains approximately 10.3 MJ of stored energy, about 0.004% of the cycle
load. This is a nearly periodic component state, not an exact root. Radiation
from the fin tips changes rapidly on deployment because finite fins cool away
from water temperature; that behavior is visible in the lower-left plot.

## Verification and remaining physical boundaries

The network conserves water and total internal energy, including nitrogen and
finite metal, during nonuniform expansion. An independent finite difference of
stored energy checks the differential balance. Holding water temperature fixed
recovers the separately implemented steady radiating-fin solution. Property
values and cp are checked against direct HEOS calls, and the table rejects
unsupported states instead of extrapolating across boiling/freezing.

At 8 × 6 resolution, tightening integration tolerance from 2e-8 to 2e-9 changes
the first-pass peak by **0.0000344 K**. Doubling both spatial resolutions changes
the fifth-pass peak by **0.573 K**; that spatial difference is larger than solver
error and is reported rather than hidden. Carried-pass conservation errors are
milligrams to a few grams of 288.72 t water and a few kJ of approximately 249 GJ
heat. Integrating the interpolated forcing differs from its known integral by
at most about 1 MJ in these cases, negligible for temperature but retained in
the report. Runs take roughly **5–14 seconds**, below the 180-second cap.

The store water, nitrogen and pressure skin are presently at one blended local
temperature; headers also lump their metal with water. Load-side exchangers,
store mixing and finite shell thermal penetration still need bounds. Fin roots
have finite capacity and film/bond resistance, while full deformation, seals,
coatings, isolation of leaks and repeated deployment remain unqualified. The
fin/support mass calculation is not a fatigue or manufacturing design.

The next coupled implementation must replace the old warm inventory/radiator
mass and volume, carry these additional states, pay pumping through the actual
power allocator, return the live warm temperature to compressor/cryogenic/feed
models, and restore reserve/battery/thermal closure externally. Adding this
component on top of the existing ideal radiator would double-count hardware.

## Reproduction

```
.venv/bin/python -m investigations.thermal_recovery.transient_radiator_run --rated-MPa 3.5 --rtol 2e-8 --output results/transient/warm_loop/rated35_pass1
.venv/bin/python -m investigations.thermal_recovery.transient_radiator_run --rated-MPa 3.5 --rtol 2e-8 --initial-state results/transient/warm_loop/rated35_pass1/final_state.json --output results/transient/warm_loop/rated35_pass2
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.thermal_recovery.transient_radiator_report
.venv/bin/python -m pytest -q tests/test_transient_radiator.py
```

Continue the explicit handoff through five passes; use `--axial 16 --transverse 12`
for the refined sequence. Named directories refuse overwrite. Exact initial/final
states, the failed 3 MPa rating case, summaries and curated profiles are retained.
Full spatial histories are regenerable. [Results](transient_radiator_results.json),
[equations](transient_radiator.py) and [evidence manifest](transient_radiator_evidence.json)
identify the scope and reproduction inputs. Issue #14 remains open for full
spacecraft coupling and the physical hardware limits above.
