# When mixing happens changes what the cold gas contains

Adding LN₂ after dissociation can produce a momentarily cold parcel while leaving
most of its atomic oxygen present. Recombination then reheats it. An ideal
homogeneous mixture prepared before dissociation can have almost the same eventual
temperature yet a very different atomic-oxygen history during the first minute.
This distinction supports investigating upstream injection; it does not establish
that an actual injector can achieve that initial condition before energetic
collisions or contact with the first sheet.

This is a component investigation for #9. The primary model, optional mixing
support, hardware budgets and published payoff are unchanged. The result is not
a reusable-material limit or a prediction of captured mass.

![Homogeneous mixing histories and volume](mixing.png)

## Same energy and elemental inventory, two chemical histories

The input is the neutral Air-5 parcel used in the [quench study](KINETICS.md):
5,669.28 K, 413.455 Pa, and **31.2046 MJ/kg enthalpy**. Its original nitrogen and
oxygen proportions are 0.755/0.232, renormalized after omitting argon. Argon and
ions are excluded; this explains small differences from the preceding full
[equilibrium table](README.md). Each case contains one kilogram of new air and
`r` kilograms of recycled nitrogen. No arrival kinetic energy is assigned to
coolant already aboard, and no coolant mass is counted as new product.

The injected nitrogen starts as saturated liquid at 100 kPa, about 77 K. Its
real-fluid enthalpy is shifted to the same NASA9 reference as the gas by matching
pure nitrogen at 298.15 K. At a prescribed comparison pressure,

```
h_mix = (h_new_air + r h_LN2) / (1 + r)
```

Two preparations use that identical enthalpy and the same elemental inventory:

- **After dissociation:** retain the hot parcel's chemical composition, add
  molecular N₂, and solve the chemically frozen mixed temperature. Initial
  atomic-oxygen mass is unchanged by dilution.
- **Before dissociation:** put the same elements into N₂/O₂ molecules and solve
  the frozen temperature at that same mixed enthalpy. This is an ideal prepared
  state, not a solved pre-shock mixing process. Its higher initial temperature
  reflects energy that is not yet stored in dissociation.

Each prepared parcel subsequently reacts adiabatically at constant pressure for
600 seconds with the existing single-temperature Air-5 mechanism. There is no
additional cold bath, plate, compression or heat-pump action in this interval.
Enthalpy includes chemical formation energy and pressure-volume work. The parcel
can expand or contract; it is not simultaneously a fixed-volume bottle. A real
receiver instead needs its own mass/volume/energy equations and suction boundary.

## Results at the reference pressure

The atomic percentages below refer to the **oxygen element**, not to all gas
mass. The 60-second samples are interpolations of saved histories, not a claim
that gas resides at the mouth for the entire collection interval.

| LN₂ kg / new-air kg | Post-dissociation mixed T, K | T after 600 s, K | Atomic oxygen after 60 s | Atomic oxygen after 600 s | Half of initial atomic O remaining, s |
|---:|---:|---:|---:|---:|---:|
| 2 | 2,135 | 4,625 | 99.47% | 99.47% | Not reached |
| 5 | 1,112 | 3,617 | 97.88% | 97.88% | Not reached |
| 10 | 589 | 2,279 | 36.29% | 20.75% | 35.02 |
| 15 | 375 | 1,635 | 19.00% | 2.488% | 15.20 |
| 20 | 259 | 1,258 | 10.84% | 1.293% | 7.675 |

For **15:1 before dissociation**, the ideal molecular preparation starts at
1,641.14 K. It remains near that temperature, with only **0.000983% atomic oxygen
at 60 s** and **0.009812% at 600 s** in this mechanism. Both preparations share an
eventual equilibrium of 1,639.22 K and 0.1560% atomic oxygen. Neither has reached
that chemical equilibrium at 600 s. Near-equal bulk temperatures therefore do not
imply equal atomic-oxygen exposure. At 10:1 the molecular case reaches 12.36%
atomic oxygen by 60 s, so modest dilution is not a general suppression mechanism.

The nitrogen reactions also matter. Much of the rapid reheating occurs while
oxygen remains predominantly atomic; it would be incorrect to attribute the
entire heat release to oxygen recombination alone. The plotted small early dip
and recovery in atomic oxygen follows exchange chemistry as the parcel heats.

At 15:1, reducing the imposed pressure tenfold leaves **83.04% atomic oxygen after
600 s**. Raising it tenfold reduces the half-time from 15.20 to **0.1520 s** and
leaves 0.05247% atomic oxygen. These are separate prescribed-pressure parcels;
the study does not supply free compression work or infer a new inlet pressure.

## The volume penalty survives the initially low temperature

At 15:1 and 413.455 Pa, the post-dissociation mixture initially occupies
**4,508 m³ per kilogram of new air**. By 600 seconds it occupies **18,752 m³/kg**,
close to the 18,793 m³/kg equilibrium value. Reheating outweighs the particle-count
reduction from recombination. The initial cold density is therefore unsuitable
as a permanent tank-sizing credit. These are parcel-specific volumes at the
declared low pressure, not a proposed tank capacity or the higher-pressure aft
receiver's state.

At 25.2:1 and 30:1, instantaneously vaporizing the liquid while freezing the hot
chemical composition would require a temperature **below the 200 K gas-table
boundary**. Those two initial preparations are recorded as outside the model's
domain. No temperature clamp, extrapolated kinetic result or physical design
rejection is substituted. Coupled evaporation/reaction and potentially transient
condensed nitrogen need a different preparation model. Their molecular-start and
equilibrium comparisons remain inside the declared thermodynamic range.

## Recovery energy must retain the coolant's initial state

If all coolant is recovered to its original liquid state and all new N₂/O₂ is
collected as pure liquid, the mixed gas's enthalpy drop is **31.6298 MJ per kg of
new air**, independent of `r` in this ideal lossless accounting:

```
H_in  = h_new_air + r h_LN2
H_out = h_new_liquid_products + r h_LN2
H_in − H_out = h_new_air − h_new_liquid_products
```

This is **not equal refrigeration electricity** and does not eliminate a
compression/separation penalty. The first law is `Q_rejected − W_input = H_in −
H_out`; real compressors and heat pumps add work and rejection load. Mixing moves
the arriving energy into a much larger, colder inventory, changing the
temperature levels at which refrigeration must act. It also increases compressor
throughput and circulating inventory. Counting `r` kilograms as new production,
or multiplying every heat duty by `1+r` while forgetting the liquid's initial
enthalpy, would both be incorrect.

## What the evidence supports

The [NASA9 thermodynamic formulation](https://cantera.org/stable/reference/thermo/species-thermo.html)
provides consistent species enthalpy, entropy and heat capacity, including
formation energy. The [CoolProp nitrogen documentation](https://coolprop.org/fluid_properties/fluids/Nitrogen.html)
identifies the real-fluid equation of state used for the liquid endpoint. Neither
source supplies an injection or chemical-rate model. Rates and their primary
source cross-checks are documented in [KINETICS.md](KINETICS.md), including the
SU2 implementation revision and the NASA RP-1232 reaction framework.

The rate model's low-temperature reverse rates, single common-mode temperature,
and missing ions remain uncertainties. The 2:1 molecular-start parcel begins
near 8,000 K, making its neutral-only chemistry a particularly weak physical
approximation. Homogeneous instantaneous mixing and evaporation omit the very
processes that would decide whether a real leading edge is protected. Local
energetic collisions, hot streaks, diffusion and catalytic wall recombination can
matter even when a final equilibrium mixture is mostly molecular.

The useful conclusion is a requirement on a future inlet calculation: retain
mixing location, species memory, chemical energy, pressure and actual residence
time. A cold scalar gas temperature alone cannot certify low atomic-oxygen
exposure. No erosion rate, reusable perigee, paid injector hardware or new payoff
is inferred here.

## Verification and reproduction

Seventeen preparations include two explicit out-of-domain states, a tighter
replay and pressure sensitivities. The fifteen integrations finish in about
three seconds combined. Worst total-enthalpy residual is **0.77 J per kg new
air**, below 3×10⁻⁸ of the arriving inventory. Element and total-mass errors are
tested independently. Tightening relative tolerance 10⁻⁹→10⁻¹¹ changes the 15:1
oxygen half-time by 3.1×10⁻⁷ s and final temperature by less than 10⁻⁶ K. These
checks establish numerical accounting, not kinetic accuracy.

```
.venv/bin/python -m investigations.reacting_inlet.mixing_run --output-root /tmp/new-mixing-study
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.reacting_inlet.mixing_plot
.venv/bin/python -m pytest -q tests/test_air5_mixing.py
```

The runner refuses to overwrite an existing output directory. The plotter reads
the committed [result register](mixing_evidence/results.json) and saved curves.
The register includes source/data hashes, library versions, initial states,
rejected preparations and all conservation/replay diagnostics.
