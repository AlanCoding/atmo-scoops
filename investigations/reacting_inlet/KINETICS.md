# Chemical heat and reaction time after a quench

The earlier equilibrium calculation left most of the stagnated parcel's energy
in dissociated molecules. A finite-rate neutral-air batch calculation now shows
why that energy cannot disappear when translational temperature is reduced.
In the illustrative 1,000 K quench, only **4.364 MJ/kg** is removed immediately;
holding the parcel at that temperature then removes another **23.323 MJ/kg**
through reactions over 600 seconds. Without that continued heat extraction,
the same initially quenched gas reheats to **5,401 K**.

This is an isolated chemistry investigation for #9. It is not a shock, mixing,
plate-catalysis, oxidation, capture or reusable-material calculation. No primary
cycle or payoff changes, and no cold-bath hardware is supplied free.

## Boundary and species definitions

The starting parcel is neutral Air-5 (`N2, O2, NO, N, O`) at equilibrium at
**5,669.28 K and 413.455 Pa**, the temperature/pressure pair from the preceding
[stagnation comparison](README.md). Initial air proportions are 0.755 N₂ and
0.232 O₂, renormalized after omitting argon. The neutral-only mechanism also
omits the small ion population in the earlier equilibrium result. Its initial
density is **1.39431e-4 kg/m³**. These explicit inputs make the comparison
reproducible; they are not a newly solved inlet state.

The initial parcel contains approximately 58.60% atomic nitrogen and 23.48%
atomic oxygen **by total mass**. These are distinct from the plotted fraction of
each *element* that remains atomic. Nitrogen chemistry therefore carries a large
energy burden too; this is not solely an atomic-oxygen problem.

The thought experiment instantaneously changes temperature while keeping
composition and density fixed. Afterward, a closed constant-volume batch evolves
with either prescribed constant temperature or no external heat exchange. The
tenfold-density cases are separate initial parcels with the same composition;
they isolate density dependence and do not credit free compression work.

For the fixed-volume isothermal case, the bath heat-removal rate is
`q_out = -sum(u_molar,k omega_k)/rho`. For the adiabatic case it is zero and
`dT/dt = -sum(u_molar,k omega_k)/(rho cv)`. Formation energy is inside the species
internal energies. It is not added a second time as an external heat source.
An additional constant-pressure family replaces internal energy/cv by
enthalpy/cp, thereby retaining pressure-volume work. It brackets a different
mechanical boundary rather than silently assuming that a parcel must remain
at its hot, dilute density while it cools.

## Reaction-rate cross-check and limitations

Forward Park rates were checked against the **Air-5 implementation** in
[SU2 revision 7048fd3](https://github.com/su2code/SU2/blob/7048fd35f56d4bf52e586429d6746a36a10255f8/SU2_CFD/src/fluid/CSU2TCLib.cpp),
lines 458–535. Three third-body reactions plus two exchange reactions reproduce
the 17 neutral channels by applying atomic-collider efficiencies. The conversion
from cm³/(mol s) to m³/(kmol s) is explicitly tested. Reverse rates follow the
same NASA9 thermodynamics used by Cantera, rather than SU2's separate fitted
equilibrium constants. This is therefore not a bit-for-bit SU2 replay.

The published [SU2-NEMO Table A1](https://www.mdpi.com/2226-4310/8/7/193)
contains apparent transcription errors: several listed reactions do not balance
atoms, the atomic-collider O₂ activation temperature differs from the code,
and the final neutral exchange prefactor is 8.4e17 in the table versus 8.4e12
in the implementation. Here O₂ dissociation uses 59,500 K and that exchange uses
8.4e12 in the table's cgs units. Element conservation and explicit rate tests
prevent silently copying the inconsistent entries.

[NASA RP-1232](https://ntrs.nasa.gov/api/citations/19900017748/downloads/19900017748.pdf?attachment=true),
printed pp. 8–12, explains finite-rate species production, third-body
efficiencies and reverse rates from equilibrium constants. It also distinguishes
thermal nonequilibrium from chemistry. Our calculation imposes a **single common
mode temperature**; it does not reproduce the cited two-temperature shock-bath
benchmarks. Low-temperature reverse-rate extrapolation, absent ions/argon,
diffusion and unknown wall catalysis remain uncertainties. These rates do not
establish a molecular lifetime in the actual inlet or a surface erosion rate.

## Reaction times under the declared bath conditions

Times below are roots of the integrated history, not coarse sampled crossings.
“Half O” means half of the initially atomic oxygen remains atomic, not that half
of all gas has reacted. A dash means the threshold is not reached within 600 s.

| Held temperature | Density factor | Initial pressure after quench, Pa | Half N, s | Half O, s | One-tenth O, s | Atomic share of oxygen element at 600 s |
|---|---:|---:|---:|---:|---:|---:|
| 1,000 K | 1 | 72.93 | 0.2828 | 10.199 | 108.29 | 2.382% |
| 1,000 K | 10 | 729.29 | 0.002830 | 0.10203 | 1.0830 | 0.02769% |
| 2,000 K | 1 | 145.86 | 0.6351 | 28.942 | 338.04 | 6.528% |
| 2,000 K | 10 | 1,458.58 | 0.006351 | 0.28926 | 3.3099 | 0.8049% |
| 3,000 K | 1 | 218.79 | 0.7931 | — | — | 90.66% |
| 3,000 K | 10 | 2,187.87 | 0.007931 | — | — | 62.74% |

The approximately hundredfold change in the cold half-times for tenfold density
is consistent with the third-body character of this example. It must not be
used as a universal power law when exchange chemistry, equilibrium or wall
recombination controls the result. At 3,000 K, continued oxygen dissociation
balances recombination before the half threshold is reached.

In the base 1,000 K batch, pressure falls from **72.93 to 40.37 Pa** even though
neither mass, volume nor temperature changes: recombination reduces the number
of gas particles. A reduced chamber model with frozen molecular gas constant
cannot reproduce that chemical contribution to density/pressure. The current
gas model consequently needs a reviewed reaction/enthalpy reduction before
these histories could be used to alter its compressor or storage predictions.

## Holding the reference pressure instead

The preceding low-density bottle is not the only relevant limit. A parcel
maintained at **413.455 Pa** contracts as it cools and recombines. Its reaction
times are much shorter than the fixed-hot-density case:

| Held temperature | Half N, s | Half O, s | One-tenth O, s | Specific volume immediately after quench / at 600 s, m³/kg |
|---|---:|---:|---:|---:|
| 1,000 K | 0.007095 | **0.13924** | 1.1415 | 1,265.06 / 696.87 |
| 2,000 K | 0.06398 | **1.5442** | 13.919 | 2,530.12 / 1,396.99 |
| 3,000 K | 0.18018 | — | — | 3,795.18 / 2,448.09 |

At 1,000 K this bath removes **23.644 MJ/kg** of subsequent reaction heat; its
enthalpy balance includes work associated with contraction. This is still a
prescribed external pressure and temperature, not the solved shock support,
heat-transfer conductance or residence time of a chamber. It demonstrates why
both density and mechanical boundary must accompany a quoted chemical time.
The 10.2 s oxygen half-time of the dilute bottle must not be applied directly
to the operating mouth.

## A cold instantaneous temperature is not a cold energy inventory

With no further heat removal after the 1,000 K quench, the batch reheats rapidly
to 5,401.42 K. Its endpoint agrees with an independent constant-energy/volume
equilibrium solution. Roughly 99.86% of its oxygen element remains atomic.
Recombination and the resulting heating compete; simply delaying heat removal
does not preserve the initially assigned low temperature.

The isothermal histories require continued access to a heat sink during this
reaction process. Solid stores, mixing, catalytic surfaces and later coolant
recovery can distribute that duty differently. This result does not decide
which arrangement is best. It does establish that future reduced coefficients
must carry both chemical energy and particle count, with an explicit destination
for reaction heat. The proposed low-incidence entry and upstream mixing still
need spatial flow and gas–surface analysis; a well-mixed bath cannot decide them.

![Finite-rate quench comparison](kinetics.png)

## Verification and reproduction

The five-species network conserves N and O exactly in its stoichiometry. At
equilibrium its forward/reverse fluxes balance to the test tolerance. All thirteen
runs conserve mass fractions and elements within 1e-10. The worst independent
`u + Q_removed` (or constant-pressure `h + Q_removed`) residual is 0.0028 J/kg
against tens of MJ/kg. Tightening relative
tolerance 1e-9→1e-11 changes the 1,000 K oxygen half-time by 2.3e-7 s and the
adiabatic final temperature by 1.5e-7 K. These are numerical checks, not kinetic
accuracy claims. The bounded Jacobian helper avoids inactive-ledger derivative
overflow without changing chemistry. The complete thirteen-case study takes
about seven seconds on the development machine. The held-pressure 1,000 K
oxygen half-time changes by 2.3e-9 s in its separate tighter replay.

```
.venv/bin/python -m investigations.reacting_inlet.kinetics_run
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.reacting_inlet.kinetics_plot
.venv/bin/python -m pytest -q tests/test_air5_kinetics.py
```

The runner protects completed evidence from overwrite. Use `--output-root` with
a fresh directory for replay. [The result register](kinetics_results.json)
stores initial states, library/data/source hashes, rate-source revision, all
case outcomes and compact-curve hashes. Issue #9 remains open for finite-mode
relaxation, reacting flow, transport and surface/lifetime validation.
