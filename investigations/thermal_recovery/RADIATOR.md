# Finite water-radiator transport and installed mass

A tube-and-fin radiator at the development case's **441.05 K** warm peak rejects
**68.95 MW**, compared with **99.03 MW** if its entire area were at the coolant
inlet temperature. Pump input is **0.228 MW**, leaving **68.73 MW** net cooling.
The principal penalty in this example is the temperature field, not pumping.
This is a steady component calculation with explicit hardware. It is not a
replacement closed-cycle payoff, nor a claim that the radiator can be deployed
and retracted repeatedly in the allotted time.

## Defined component

The [real-water store comparison](WATER_STORE.md) supplies the temperature range;
the resized-bank source supplies 35,907.9 m² nominal physical radiator area.
Integer branches occupy **35,906 m²**, with **71,812 m²** emitting faces.
The small remaining strip is not credited. The component uses:

| Design quantity | Reference |
|---|---:|
| Parallel straight branches | 17,953 |
| Branch length | 20 m |
| Tube internal diameter / wall | 10 / 0.5 mm |
| Tube transverse pitch | 100 mm |
| Aluminum fin thickness / conductivity | 0.3 mm / 150 W/(m K) |
| Stainless tube conductivity | 16.2 W/(m K) |
| Tube-to-fin projected bond conductance | 5,000 W/(m² K) |
| Total water flow | 900 kg/s |
| Inlet operating / hardware rated pressure | 2 / 3 MPa |
| Total equivalent full-flow header length | 200 m |
| Header internal diameter | 0.5 m |
| Header/fittings minor-loss sum | 10 |
| Pump/motor efficiency | 70% |
| Emissivity / effective space view | 0.85 / 0.8 |
| Environmental absorption | 80 W/m² per face |

These dimensions and interface capabilities are declared comparison choices.
The 200 m header allowance represents total supply and return length at full
flow; a distributed manifold would need its own network calculation. The minor
loss, bond conductance, support mass and pump specific power are exposed, not
silently supplied by the heat-transfer correlation. A 20 m tube path is not an
assertion that a 20 m rigid panel fits inside the craft.

## Fluid film, conduction and radiation

Water uses HEOS properties at the local pressure and enthalpy. Each parallel
branch integrates

```
mdot_branch dh/dx = −q_line
dP/dx = −f_D rho u²/(2 Di)
```

The negligible kinetic-energy change is separately reported. The Darcy factor
is distinguished from the Fanning factor; confusing them would make a fourfold
pressure-loss error. For the turbulent branch the adopted equations are

```
f_D = (0.79 ln Re − 1.64)^−2
Nu = (f_D/8)(Re−1000)Pr / [1+12.7 sqrt(f_D/8)(Pr^(2/3)−1)]
Nu_corrected = Nu (Pr_bulk/Pr_inner-wall)^0.11
```

[INL's RELAP-7 closure report](https://lwrs.inl.gov/content/uploads/11/2024/03/RELAP-7_Closure_Correlations.pdf),
§6.1.1.1, equations 226–230, documents the same Gnielinski law in Fanning-factor
notation and the wall-property correction. Here, a bounded local solve finds
the inner-wall state; it is not confused with the colder fin root across the
tube wall and bond. The adopted turbulent domain is Re 4,000–5 million and
Pr 0.5–2,000. Transitional states are rejected. The laminar 3.66 limit is retained
as a separate constant-wall branch, not used as an all-Re approximation.

Reference branch Re is **34,929–39,348**, Pr **1.043–1.153**, and water speed
**0.696–0.709 m/s**. The wall-property multiplier is 0.99945–0.99950. The 20 m
length is 2,000 internal diameters; this is predominantly developed turbulent
flow, with no entrance enhancement credited. Headers use a smooth-wall
Colebrook friction root, separately from heat transfer; their Re is about
13.3 million. Smoothness and uniform branch distribution remain assumptions.

Each tube feeds two fins. For half-clear-span `w=(pitch−Do)/2`, conduction obeys

```
k t d²T/dy² = 2 [epsilon F sigma T^4 − q_abs]
dT/dy(w) = 0
q_line = 4 integral_0^w [epsilon F sigma T(y)^4 − q_abs] dy
         + 2 Do [epsilon F sigma T_root^4 − q_abs]
q_line = G_line (T_water − T_root)
1/G_line = 1/(h pi Di) + ln(Do/Di)/(2 pi k_tube) + 1/(h_bond Do)
```

The root strip and fins together have the specified projected physical area;
the tube circumference is not added as free radiating area. A nonlinear finite-
volume solve determines root and fin temperatures. At the inlet, water is
441.05 K, root approximately **436.20 K**, and the midpoint between tubes about
**395.36 K**. Water exits at **423.35 K**. Thus even a good fluid film cannot make
the entire thin fin emit at 441 K.

[NASA-CR-128913](https://ntrs.nasa.gov/citations/19730015219), Appendix B, gives
the one-dimensional radiating-fin framework and defines effectiveness against
an isothermal fin. The present implementation additionally couples two fins to
finite film/bond resistances and axial coolant cooling.
[NASA-CR-171764](https://ntrs.nasa.gov/citations/19840012554), Table 5-5, reports
an inferred fin effectiveness of 0.935 versus 0.943 design for a tested flexible
panel. That panel used different geometry/materials; those values are evidence
that fin performance is measured, not a transferable coefficient for our panel.

## Pumping, mass and folded envelope

The straight branches lose **10.07 kPa**; the declared headers/fittings lose
**151.45 kPa**. Total pressure loss is 8.08% of inlet pressure. Pump electrical
input is returned as heat in the net cooling calculation. The hottest-fluid
saturation pressure is checked against the lowest conservative loop pressure.
No boiling credit, vapor compressor or uncharged heat pump is hidden here.

| Installed item | Mass, t |
|---|---:|
| Aluminum fins | 29.084 |
| Stainless branch tubes | 47.555 |
| Pressure-rated headers | 17.283 |
| Water in tubes and headers | 66.146 |
| Pump/motor at declared 500 W/kg | 0.457 |
| Supports/deployment allowance at 2 kg/m² physical | 71.812 |
| **Total before system contingency** | **232.337** |

Tube and header walls pass an ideal closed-end thick-cylinder von Mises screen
at 3 MPa and a declared 100 MPa allowable. Density and tube conductivity follow
the [316/316L data source used for the water store](WATER_STORE.md); this is not
a certified welded/cyclic allowable. The header wall is 6.76 mm. Panels occupy
**764.80 m³** as a tube-diameter/fin/10 mm-clearance stack; the header cylinder
envelopes add **41.42 m³** before joints, pump packaging and global packing
clearance. Fluid and solid volumes are retained separately. The layout is not
yet collision checked or a deployment-mechanism design.

The old primary allowance is **359.079 t**, or 10 kg per physical m² because its
5 kg/m² coefficient applies to two faces, with 718.16 m³ folded allowance. It is
therefore possible for a physically less effective radiator to remain within
the old mass allowance. The present support estimate is a capability, however:
raising it from 2 to 5 kg/m² makes the same panel **340.055 t**. Water already
charged to the finite store must be repartitioned before integrating the loop;
adding this table wholesale would double-count any shared fluid.

## Trade and required area

All these rows keep total flow and nominal radiator area fixed:

| Tube pitch / fin thickness | Net cooling at 441 K, MW | Installed mass, t |
|---|---:|---:|
| 50 / 0.3 mm | 82.124 | 307.523 |
| 100 / 0.3 mm | 68.726 | 232.337 |
| 200 / 0.3 mm | 45.886 | 194.800 |
| 100 / 1 mm | 78.118 | 300.198 |
| 200 / 1 mm | 62.368 | 262.656 |

Wider spacing saves plumbing but weakens lateral conduction. Thicker fins
recover part of the radiation at a material cost. Doubling water flow raises
gross cooling only from 68.95 to **71.74 MW**, while pump input rises to
**1.79 MW**. Halving it gives 64.03 MW and 0.029 MW pumping. A fivefold poorer
bond gives 62.32 MW; lowering view factor to 0.5 gives 46.33 MW. The full register
also reports 340, 400 and 450 K conditions, preserving unsupported states.

Matching the original **99.03 MW net** peak duty, including pump heat, requires
**53,654 m²** with the 0.3 mm / 100 mm panel: **49.4% more area**, **319.36 t**
installed and **1,184.25 m³** of panel/header envelopes. A 1 mm / 100 mm panel
needs 46,774 m² but weighs 374.03 t. Matching one peak does not prove cyclic
recovery, and these cases are not a global mass optimum.

The baseline branch residence time is **28.5 s** and its finite fluid inventory
is 66 t. These are substantial on deployment and thermal-transient timescales.
A cycle replacement must carry fluid/panel energy and connect actual store
pressure, supply/return enthalpy, finite load-side exchangers and freeze/control
logic. A memoryless cooling multiplier would discard that physics. The current
primary model and its reported payoff have therefore not been changed here.

## Verification and reproduction

The fin solver recovers the independent linear-radiation `tanh(mL)` solution,
shows second-order mesh convergence, conserves the nonlinear heat balance, and
approaches the isothermal limit. It also admits environmental heating of a cold
fin instead of clipping that heat away. Increasing transverse cells from 32 to
64 and tightening axial integration changes reference heat by **0.00801%**.
The neglected kinetic-energy term is below 9 W versus 69 MW of heat.

```
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.thermal_recovery.radiator_screen
.venv/bin/python -m pytest -q tests/test_radiator_transport.py
```

[Equation module](radiator.py), [numerical register and source hashes](radiator_results.json),
and [temperature/geometry comparison](radiator_transport.png). The numerical
domain checks, pressure walls and explicit inventories are implemented. Full
transient loop integration, coatings, freeze protection, leak isolation,
deployment connections and repeated-cycle mechanical life remain in #14/#12.

The [transient loop study](TRANSIENT_RADIATOR.md) now carries finite water and metal
energy, nitrogen-backed expansion and pump demand through five prescribed-load
cycles. It replaces the steady component assumption for that investigation,
without yet promoting a new coupled spacecraft payoff.
