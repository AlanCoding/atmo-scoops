# Finite recuperator cores: area, mass and pressure loss

The [finite refrigeration train](PROCESS_PRESSURE.md) needs substantial
recuperation. This calculation gives that conductance a physical core instead
of treating effectiveness as a free efficiency input. At **1 kg/s of air and
400 K**, the 5-bar, 98%-effectiveness example needs **90.0 t of core metal,
213.8 m³ of core envelope and 1.78 t of circulating Neon inventory inside the
cores**. These are component-screen results, not a complete plant or a new
spacecraft payoff.

The comparison matters because the coupled development case retains a
**149.83 t allowance for the entire liquefaction plant**. Its adequacy cannot
be established by a cold-duty scaling alone. Core metal is one entry; headers,
pressure containment, insulation, product exchangers, machinery, drives,
separation and installation still have to fit in the total. No mass is
subtracted from the current plant on the strength of this calculation.

![Finite recuperator sizing](recuperator_cores.png)

## Evidence and declared geometry

[Chang et al.'s ICEC25/ICMC2014 author poster](https://indico.cern.ch/event/244641/contributions/1563326/attachments/418305/580966/P1.3-5_ICEC25-ICMC_2014_Chang_Poster.pdf)
shows fabricated plate-fin exchangers for a helium Brayton refrigerator.
The fin drawing labels 1.3 mm spacing, 3 mm height and 0.1 mm thickness;
the fins are **serrated**. HX-A is drawn 1,680 × 425 × 500 mm, HX-B
(970 + 490) × 309 × 500 mm, in a 1,300 mm diameter × 1,800 mm cryostat.
Published duties are 141 kW for HX-A, and 66 kW He/He plus 10 kW He/LN₂
for HX-B. The poster publishes no equipment mass. Those exchanger duties
must not be mistaken for net refrigeration output. This supplies a real
fabrication/geometry comparison, not a Neon mass-scaling law or validation
of the present straight-fin performance.

The modeled family has **straight rectangular passages**, 1.3 mm clear width,
3 mm height, 0.1 mm fins and an explicitly selected **0.3 mm separating plate**.
Alternating high/low-pressure layers have equal free area. The calculation
uses a homogenized large stack; it does not choose commercial module counts,
side bars or header geometry. No serrated-fin enhancement is credited.

Metal density is 2,700 kg/m³ and conductivity is provisionally 150 W/(m K),
with 75/250 W/(m K) sensitivities. For context, the
[NIST 3003-F correlation](https://www.nist.gov/mml/acmd/aluminum-3003-f-unsa93003)
gives approximately 141, 147, 157, 165 and 178 W/(m K) at 80, 100, 150,
200 and 300 K. Its 4–300 K data do not qualify an extrapolation to our
400 K warm end. The constant-conductivity screen is labelled as such;
brazing, alloy temper, fatigue, thermal contraction and containment are not
qualified by its density/conductivity inputs.

## Equations and validity

`recuperator.py` solves both gas temperatures and pressures, the metal
wall temperature, and axial heat conduction along the core. HEOS Neon supplies
enthalpy, density, heat capacity, sound speed and thermodynamic derivatives.
The counterflow boundary conditions specify hot inlet at one end and cold
inlet at the other; both metal ends are adiabatic. A component boundary-value
solve is appropriate here. It is **not** repeated orbit integration or a hidden
cycle-closure loop.

For each stream, the steady balances retain kinetic energy:

\[
\dot m\,d(h+u^2/2)/dx = \dot q'_\text{stream},\qquad
 d(P+G^2/\rho)/dx = \mp f_DG^2/(2\rho D_h).
\]

Here `G = mass flow / free area`; the two signs represent opposite stream
orientations. Transverse conductance includes gas films, finite fin efficiency
`tanh(m b/2)/(m b/2)`, and separating-plate resistance. The wall conducts
`q_axial = −k A_m dT_wall/dx` and receives the difference between the two local
stream heat rates. Core volume is **two fluid volumes plus actual metal**.
Neon inventory is the integral of local density through both fluid volumes.

Fully developed rectangular-duct isothermal-wall Nusselt number and Darcy
friction use the Shah–London aspect-ratio relations. The Darcy polynomial is
also checked against the independently published exact rectangular-duct
comparison in
[Hodes et al., *Journal of Fluid Mechanics* (2023), §3, equation 3.5](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/fully-developed-flow-through-shroudedfin-arrays-exact-and-asymptotic-solutions/80BCA5C69D1A6F51FFF30173615C9BF8).
[Wibulswas's original duct calculations](https://discovery.ucl.ac.uk/id/eprint/1381757/)
establish the fully developed/thermal-entry distinction. The code checks the
square-duct Nusselt limit and recovers the independent balanced-flow
`effectiveness = NTU/(1+NTU)` result when properties are constant and axial
conduction is suppressed.

The default case stays at **Re ≈ 375–1,280**, Mach below 0.01 and Kn below
0.001; this is a continuum laminar screen. It does not use the scoop inlet's
rarefied-flow approximations. Hydrodynamic entry length is of order
`0.05 Re Dh`, much smaller than the several-metre flow paths here. Entrance,
exit, distribution and header losses remain additional costs. We reject the
laminar interpretation at Re ≥ 2,000 rather than switching correlations to
rescue a favorable design.

**Transport-data qualification matters.** The installed CoolProp version
supplies real Neon thermodynamics but no Neon viscosity/conductivity model.
The code therefore interpolates the zero-density values in
[Bich, Millat and Vogel (1990), Table 6](https://srd.nist.gov/jpcrdreprint/1.555846.pdf),
restricted to 70–500 K. It does not substitute air properties or claim that
the source's dilute-gas accuracy applies at 0.3–1.05 MPa. Independent ±20%
conductivity and +20% viscosity cases are **scenario sensitivities, not a
validated uncertainty interval**. A dense-Neon transport correlation and
variable-property wall corrections are required for hardware qualification.

The wall-conduction treatment follows the physical distinction emphasized by
[Hansen, White and Klebaner, FERMILAB-CONF-11-261-AD](https://arxiv.org/abs/1209.1338):
more conductive material helps transverse exchange but also transports heat
along the core. Their 2–4.7 K helium result is not transplanted as a material
optimum at 80–400 K.

## The nominal 5-bar process, at 1 kg/s of air

Every circuit uses 8 kg/(m² s) Neon mass flux and 98% recuperation. The first
two levels combine the N₂/O₂/Ar duties into shared circuits. The remaining six
are separate condensation/subcooling circuits. Flow is **closed-loop Neon**,
not extra captured air or propellant.

| Circuit | Neon flow, kg/s | Core path, m | Core metal, t | Larger of two core pressure losses, kPa |
|---|---:|---:|---:|---:|
| 200 K precooling | 65.29 | 4.194 | 34.124 | 1.391 |
| 130 K precooling | 23.24 | 4.651 | 13.471 | 1.341 |
| N₂ condensation | 50.97 | 4.979 | 31.624 | 1.388 |
| N₂ subcooling | 1.282 | 4.777 | 0.763 | 2.903 |
| O₂ condensation | 15.59 | 4.834 | 9.390 | 1.356 |
| O₂ subcooling | 0.333 | 4.657 | 0.193 | 2.705 |
| Ar condensation | 0.653 | 4.862 | 0.396 | 1.361 |
| Ar subcooling | 0.014 | 4.700 | 0.008 | 2.449 |

These losses leave room within the prior circuit's **10.5 kPa per-side
allowance** for headers and other local losses. They do not establish those
headers. The refrigerator work calculation retains its original loss allowance;
this screen does not silently credit lower electricity from the bare cores.
Each core is sized to the specified recuperator effectiveness at the circuit's
inlet conditions, with actual core outlet pressure solved independently.

The mass and transverse envelope scale linearly with design flow by adding
parallel channels. Length and pressure loss do not. The totals above are a
**400 K design point**, not a sizing certificate over the complete coast.
The saved 5-bar coast reaches 1.560 kg/s at 366 K; a fixed plant must meet that
point and the warmer, lower-flow parts of the coast. Multiplying by the peak
flow without checking temperature is not a complete off-design calculation.

## Trades and validation

At the N₂-condensation boundary, per 1 kg/s Neon:

| Mass flux, kg/(m² s) | Path, m | Core metal, kg | Larger pressure loss, kPa | Maximum Re |
|---:|---:|---:|---:|---:|
| 4 | 2.963 | 738.4 | 0.424 | 540 |
| 8 | 4.979 | 620.4 | 1.388 | 1,079 |
| 12 | 7.203 | 598.4 | 2.995 | 1,619 |
| 16 | 9.479 | 590.6 | 5.250 | 2,158 — outside chosen laminar domain |

Lower mass flux enlarges the metal cross-section available for longitudinal
conduction; it is not automatically a lighter exchanger. Ignoring axial
conduction at mass flux 8 gives 580.9 kg instead of 620.4 kg: **6.8% less metal**.
The 75/250 W/(m K) metal cases require 603.9/645.4 kg. Reducing gas conductivity
20% raises metal to 764.8 kg; increasing it 20% lowers metal to 524.1 kg.
A 20% viscosity increase raises the larger loss from 1.388 to 1.663 kPa, with
little change in metal because fully developed laminar Nu does not depend on Re.

At the same 1 kg/s air and 400 K boundary:

| Product pressure / recuperation | Core metal, t | Core envelope, m³ | Neon inside cores, t | Product-processing electricity, MJ/kg |
|---|---:|---:|---:|---:|
| 1 bar / 98% | 100.0 | 237.8 | 2.092 | 13.173 |
| 5 bar / 98% | 90.0 | 213.8 | 1.779 | 10.821 |
| 5 bar / 99.5% | 355.5 | 844.8 | 7.366 | 6.657 |

The last column comes from the separate pressure/process calculation and
excludes the retained separator allowance and receiver-to-1-bar compressor.
The 99.5% cores have roughly 16.6–19.5 m flow paths. The **38.5% work reduction**
from 98% to 99.5% at 5 bar requires approximately **four times the core metal**
in this family. Higher recuperation is a genuine energy/metal trade;
no improved operating payoff is
claimed until that hardware, its packages and off-design behavior enter the
coupled model. Product-exchanger metal is additional to these recuperators.

Tests cover the analytic NTU and Darcy limits, finite axial conduction,
parallel scaling, real-state energy conservation, domain rejection and tighter
boundary-value resolution. The default and 100-fold tighter tolerance runs
agree to better than 3×10⁻⁷ in the checked duty/pressure-loss quantities for
the 98% cases. Saved source hashes and complete profiles accompany each run.

```bash
.venv/bin/python -m investigations.cryogenic_process.recuperator_report --family one_bar
.venv/bin/python -m investigations.cryogenic_process.recuperator_report --family five_bar
.venv/bin/python -m investigations.cryogenic_process.recuperator_report --family high_effectiveness
.venv/bin/python -m investigations.cryogenic_process.recuperator_report --family sensitivity
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.cryogenic_process.recuperator_plot
.venv/bin/python -m pytest tests/test_cryogenic_recuperator.py -q
```

Reports refuse to overwrite evidence; use `--output /tmp/another-name.json`
for independent reproduction. This completes the finite-core sizing milestone
of [#7](https://github.com/AlanCoding/atmo-scoops/issues/7), while full separator,
storage and integrated hardware acceptance remain open.
