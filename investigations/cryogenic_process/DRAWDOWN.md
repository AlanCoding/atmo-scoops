# Capacity-limited coast processing

The finite refrigeration train changes **when** the gas becomes liquid more
than **how much** this reference can recover. Keeping the existing 15.636 MW
product-processing limit and all installed hardware gives **3,604 kg** of liquid
at 1 bar processing pressure and **3,626 kg** at 5 bar, from a 3,629 kg receiver
inventory. The additional work fits into the existing coast power and thermal
budgets in these numerical comparisons. This is useful integration evidence,
not qualification of the replacement cold box or a new optimized spacecraft.

The basis is the **355.878-day compressor-resized development case**, not the
published 306.4-day v1.0.1. Its dry mass is 17,538.061 tonnes. Every comparison
retains exactly the same hardware mass and package dictionaries, geometry,
perigee/apogee, propellant reserve, rack inventories, and operating schedule.
No initial state is re-tuned and no closure tolerance is relaxed.

## What changed in this calculation

The [equal-product pressure model](PROCESS_PRESSURE.md) replaces the reduced
Carnot-fraction refrigeration-work formula in an **offline runner**. It uses
the instantaneous feed and warm-loop temperatures, real pure-fluid enthalpies,
finite neon recuperation, explicit circuit pressure losses, and the same final
1-bar liquid enthalpies. The 5-bar case includes the product booster and liquid
subcooling. Its booster shares the existing processing electrical ceiling;
the coast air compressor and separation allowance remain separate loads.

The main forward integrator then solves receiver mass/energy, rack exchange,
warm-store energy, solar/battery allocation, and coast-compressor capacity as
usual. Receiver pressure and withdrawal are **outputs**, unlike the imposed
histories used in the earlier pressure study. All processing electricity and
the gas-to-liquid enthalpy change enter the shared warm-rejection balance.
The gaseous thruster branch remains valve-only and unchanged.

The hook is confined to `drawdown_run.py` and is removed on exit; no primary
model default has changed. Component work is tabulated over declared feed and
warm-temperature bounds. Out-of-domain states and changed composition reject
this comparison rather than silently extrapolating.

## Drawdown and recovery

![Coast processing, receiver pressure and accumulated product](drawdown_results.png)

Processing begins at **650 s**, stops at **4,200 s**, and the receiver's existing
vent/release sequence finishes at **4,320 s**. The receiver starts processing at
4,137 Pa with 3,628.862 kg. The entire approximately 59-minute processing window
is available; the poorer refrigerator uses more of it at its power limit.

| Same installed hardware | Reduced plant | Finite train, 1 bar | Finite train, 5 bar |
|---|---:|---:|---:|
| New liquid, kg | 3,628.599 | 3,603.695 | 3,625.899 |
| Receiver inventory recovered as liquid | 99.9928% | **99.3065%** | **99.9184%** |
| Gas left when processing stops, kg | 0.263 | **25.167** | **2.963** |
| Pressure at that moment, Pa | 0.285 | **27.265** | **3.209** |
| Complete plant electricity, GJ | 36.917 | **54.786** | **47.696** |
| Refrigeration electricity, GJ | 32.981 | 51.016 | 42.592 |
| Additional product booster, GJ | 0 | 0 | 1.246 |
| Peak processing electricity, MW | 15.636 | 15.636 | 15.636 |

At 1,200 s the liquid rates are **1.631 / 0.920 / 1.115 kg/s** respectively.
At 3,000 s they are **0.210 / 1.233 / 1.498 kg/s**: the reduced plant is already
evacuating its low-density tail, while the finite plants still have substantial
gas to process. Eventually all cases encounter the coast compressor's finite
low-pressure throughput. This is why extra coast time and a better refrigerator
are different levers, even with the same electrical rating.

All three cases still pass the existing numerical path and periodic conditions.
Peak warm-store temperature remains **430.872 K**, set during the dive before
these processing differences. The later extra rejection does not establish a
new peak; the existing radiator and coast sunlight recover the store and
battery within the original closure bands. This does not imply that extra
refrigeration is energetically free: the plant ledger rises by 17.869 or
10.779 GJ. It uses energy that this fixed solar system could otherwise curtail.

### Why near-zero final pressure is not proof of complete liquefaction

The 25.167 kg left in the 1-bar case is **vented**, not condensed. The modeled
vent law removes nearly all of it before the hatch-release test, leaving only
0.000155 kg at release. A plot showing that final pressure alone could hide the
production loss. Here both pre-vent mass and cumulative liquid are reported.

Atmospheric admission remains **99.9805%** in every case. The existing
`full_capture` condition tests this admission fraction. It is distinct from
the fraction of the post-thrust receiver batch recovered as liquid. The latter
is reflected in net product and therefore in the objective, but is not itself
a 99.9% acceptance condition. Likewise, passing periodic gas-inventory closure
is possible by venting the residual. These checks must not be described as
equivalent measures of collection completeness.

## Economic interpretation and limits

Holding the hardware ledger fixed, the arithmetic dry-mass/product diagnostics
would be **355.878 / 358.338 / 356.143 days**. The finite-train numbers are **not
new accepted payoffs**. In particular, retaining the existing 149.828-tonne
refrigerator allowance does not demonstrate that five/eight physical circuits,
their recuperators, product exchangers, compressors, insulation and supports
can actually be manufactured within it. Nor does the old condenser-UA bound
qualify all finite exchangers. The 5-bar case's product booster still needs a
physical mass/volume allocation.

The separator remains the declared pure-product boundary with a 0.250 MJ/kg
allowance; no measured purity/recovery or column design is claimed. Startup,
retained cold inventory, boiloff and multi-pass product storage are also
separate process requirements. This calculation isolates finite refrigeration
work and its dynamic effect before those hardware questions are settled.

The practical conclusion is narrower than a new design recommendation:
**the saved coast has enough time and power to absorb most of this particular
refrigeration penalty without resizing the spacecraft**. Further work should
size the actual cold box and evaluate residual-gas scheduling, rather than
infer an enormous new battery requirement from an imposed peak-power curve.

## Numerical checks and reproduction

The matched baseline reproduces the compressor-resized case within 0.00001 day.
Each evaluation integrates once, in about 103–105 s. Tightening relative
tolerance from 1e−8 to 2e−9 takes 138 s and changes the 1-bar product by
**−0.000351 kg**, plant energy by **−0.0158 MJ**, and shutdown pressure by
**−0.000143 Pa**. Species and energy residuals stay below 3e−11 kg and
7e−9 MJ. No gas/metal temperature reset or hidden inner cycle is used.

The independent direct-HEOS checks of the work tables have maximum sampled
relative error below 0.0014%. The simulation remains within the declared
property-table domain. Exact requests, source hashes, compact curves and
reports live in `results/transient/cryogenic_drawdown/`; raw cycle files are
reproducible ignored intermediates. The primary equations are archived in
`investigations/thermal_recovery/water_primary_source.zip`.

```
.venv/bin/python -m investigations.cryogenic_process.duty_map --pressure-bar 1 --output /tmp/duty-1-new.npz
.venv/bin/python -m investigations.cryogenic_process.drawdown_run --pressure-bar 1 --output /tmp/drawdown-1-new
.venv/bin/python -m investigations.cryogenic_process.drawdown_run --pressure-bar 1 --rtol 2e-9 --output /tmp/drawdown-1-tight
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.cryogenic_process.drawdown_report --output /tmp/drawdown-new.json
```

`--pressure-bar 0` selects the matched reduced-plant baseline; `5` selects the
finite 5-bar train. The runner uses the checked-in work tables. The report reads
the preserved named runs and never overwrites completed evidence.
