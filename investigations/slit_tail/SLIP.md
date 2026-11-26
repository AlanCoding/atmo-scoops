# Slip and the late-pass hydraulic deficit

The first-order slip correction is **too small to explain the main collection
deficit at the saved gas states**. Physical passage enlargement has a much larger
effect. Neither comparison validates the assumed effective thermal gap, and
neither is itself a new capture history or mass payoff.

The source is the [30% larger first-bank case](TABLE_REPLAY.md), which captured
93.48% in a complete pressure-coupled cycle. The calculation below holds that
case's chamber pressures and temperatures fixed and recomputes the first bank's
full-speed operating point. Its slight difference from saved flow includes the
full-speed assumption and interpolation onto a one-second grid. It does not
change the initial reserve, coolers, orbit or available atmosphere.

| Seconds after perigee | Incident, kg/s | No slip, kg/s | Diffuse slip, kg/s | Four-times pitch/depth, no slip, kg/s | Slip outlet Kn |
|---|---:|---:|---:|---:|---:|
| 0 | 41.25 | 41.50 | 41.66 | 49.30 | 0.00243 |
| 60 | 27.92 | 25.84 | 26.04 | 33.42 | 0.00377 |
| 90 | 17.26 | 13.90 | 14.15 | 20.79 | 0.00688 |
| 120 | 9.09 | 5.46 | 5.74 | 10.64 | 0.01695 |
| 150 | 4.19 | 1.44 | 1.66 | 4.07 | 0.05885 |
| 180 | 1.48 | 0.195 | 0.301† | 0.780 | 0.31644† |

† Outside the adopted first-order-slip screen. This is a labeled extrapolation,
not qualified capacity. A smaller momentum-accommodation coefficient of 0.8
raises the +120 s result only to 5.87 kg/s; that coefficient is a sensitivity,
not a measured value for reacting air on these surfaces.

![Fixed-state passage capacity](slip_capacity.png)

## Pressure relation and conventions

For an isothermal plane channel of full clearance `g`, the Navier slip length is

`b = sigma * mu * sqrt(2 R T) / p`.

The viscosity-defined mean free path used here is
`lambda = mu/p * sqrt(pi R T/2)`, so **b/lambda = 2 sigma/sqrt(pi)**.
Confusing those conventions would introduce an avoidable coefficient error.
The reduced rarefaction coordinate is `delta = p g/(mu sqrt(2 R T))`.

Integrating the local Poiseuille/slip conductance with constant T and viscosity
gives, in the repository's pressure-squared notation,

`p_up² - p_suction² + A (p_up - p_suction) = C1 mdot + C2 mdot²`,

where `A = 12 sigma mu sqrt(2 R T)/g`. The existing viscous `C1` and provisional
row-restart `C2` remain unchanged. This retains a monotone positive hydraulic
root and exactly recovers the no-slip relation when A is zero. The finite
compressor work/head/displacement/motor map is solved at the resulting suction
pressure, rather than adding a free mass-flow multiplier.

The **hard-sphere diffuse coefficient sigma=0.985**, its accommodation
interpolation, and viscosity-based conventions follow the evaluated kinetic
results in [Sharipov & Seleznev (1998), §§2.1 and 3.8](https://srd.nist.gov/jpcrdreprint/1.556019.pdf).
The independent Boltzmann comparison in [the numerical record](slip_results.json)
uses their Table 2. It shows the first-order formula already underpredicting
conductance by about 3.9% at Kn=0.113, and much more in the transition regime.
The reference distinguishes pressure-driven flow from thermal creep and heat
transport; a pressure-flow correction does not establish a cooler correlation.

[Sharipov's author-hosted rectangular-channel calculator](https://fisica.ufpr.br/sharipov/channel.html)
also exposes the full-gap and local rarefaction conventions. Its long-channel,
isothermal data are useful checks, not a substitute for finite offset rows.
[Ogiwara et al. (2023)](https://www.jstage.jst.go.jp/article/ejssnt/21/4/21_2023-052/_article)
measured nitrogen and argon conductance across Kn 0.03–10⁴ in a 0.1 mm × 50 mm,
100 mm-long channel. Their observed Knudsen minimum supports treating the
transition regime explicitly; it does not calibrate our hot, much shorter rows.

## What is paid for when passages widen

For a factor k, physical pitch and rack depth both increase by k, with plate
thickness, material inventory, broad-face area and frontal area held fixed.
The serial-row count also increases by k. Thus the old effective thermal gap
`pitch/rows - thickness` stays unchanged **as the existing hypothesis**.
Actual open fraction, viscous resistance and row-entry charge all change.

The k=4 case changes front clearance **28.96 → 120.12 mm**, rack depth
**3.579 → 14.316 m**, and rows **4 → 16**. The added rack envelope is about
**7,589.7 m³**, plus the additional inter-row clearances in installed packing.
That space must come from the aft receiver at fixed hull length. The same
thermal-gap hypothesis cannot be credited as experimentally established just
because the passage pressure calculation improves.

At the fixed perigee state the wider case has Re about **444**. A physical row
is still 0.895 m long, while the elementary entrance estimate `0.05 Re Dh`
is about **5.34 m**. Thus a wider row is predominantly developing flow. Retaining
the present row-entry allowance is a controlled comparison, not validation of
fully developed friction or heat transfer in that row.

The follow-on `passage_run.py` performs one forward cycle using the original
no-slip pressure law, recompiled packing, the enlarged first compressor, and
the existing thermal-spacing hypothesis. Its initial fill target and reserve
receive an explicit inverse-receiver-volume first guess; closure and capture
remain tested, not assumed. Saved input/summary files record the outcome,
including rejected cases. It uses the same 300-second/250,000-RHS limits.
An initial trial setup was interrupted after its geometry invariant test caught
an omitted depth scaling, which would have reduced cooler mass. That input is
retained as `factor4_setup_rejected`, not interpreted as a physical failure.

## Forward-cycle results

The completed geometry continuation improves capture but **none of these cases
meets the full-collection and cyclic-inventory constraints**. These are not
new accepted payoffs. They retain the 30% larger first bank, 84.999 km perigee,
2,000 km apogee, fixed hull, original downstream banks and thermal systems.

| Front passage factor | 1 | 4 | 8 |
|---|---:|---:|---:|
| Front rack physical depth, m | 3.579 | 14.316 | 28.633 |
| Front rack mass, t | 382.647 | 382.647 | 382.647 |
| Receiver gas volume, m³ | 85,524 | 77,892 | 67,716 |
| Receiver peak pressure, Pa | — | 5,580.18 | 6,372.13 |
| Capture | 93.4833% | **98.8198%** | **99.3682%** |
| Reserve inventory change, kg | −201.97 | −32.50 | −3.42 |
| Dry mass, t | 19,134.15 | 19,126.10 | 19,115.24 |
| New liquid in this nonperiodic pass, kg | 3,368.42 | 3,578.38 | 3,588.10 |
| Conditional arithmetic quotient, days† | 418.26 | 393.55 | 392.26 |

† Shown only to prevent these numbers being mistaken for repeatable payoff.
The first-bank hardware penalty is retained; extra rack length does not remove
compressor mass. The small dry-mass decrease comes from the changed pressure-
vessel allocation in the existing structural estimate, not free extra metal.

![Forward passage trials](passage_capture.png)

The eight-times case admits the full **9.09 kg/s** at +120 s, but admission
falls to **3.83 kg/s** against 4.19 arriving at +150 s, and **0.957 kg/s**
against 1.483 at +180 s. Its receiver also misses the adjusted fill target by
91.79 Pa, beyond the 50 Pa band. Thus reserve closure alone would not qualify it.
The four-times case has 83.97 kg uncollected; the eight-times case has 44.95 kg.

Pressure loss is not monotone across these rows when the whole cycle changes:
at each first-bank flow peak, the four/eight-times cases have pressure drops
**8.37% / 9.13%** of inlet pressure, Re **370 / 739**, and Mach **0.0731 / 0.0726**.
Serial entrance charges grow with row count, and the actual gas states and
downstream pressure history respond. The wider physical gap does not guarantee
a lower complete-system loss at every operating point.

The four-times replay tightened from rtol 1e−8 to 2e−9 completes in **273.4 s**
versus 205.1 s nominal, within the unchanged caps. Product changes by
**0.000461 kg**, capture fraction by 1.16e−8, and shaft energy by 0.000682 MJ.
The eight-times trial completes in 204.7 s. Each is one forward integration;
the failed physical constraints are retained. The next sizing step needs a
common passage/heat-transfer and compressor-balance calculation, rather than
indefinite doubling of rack length under the present thermal hypothesis.

[Exact results](passage_results.json) and [archived-source evidence](passage_evidence.json)
retain requests, invariants, compact histories, conservation and refinement.
The full generated trajectories remain ignored, regenerable files.

## Remaining qualification

The offline slip calculation records Re, outlet Kn, Mach, local pressure-gradient
scale and developing length. `Kn<=0.1`, `Mach<0.3`, `Re<1000` and a small local
gradient are screening conditions only. Offset encounters, entrance losses,
wall temperature variation, thermal creep, finite-width/end effects and actual
surface accommodation still require a common heat/momentum model. In
particular, the full-bore downstream racks are too shallow to inherit a
long-channel result without checking their entrance regions.

No slip option is enabled in the primary cycle by this investigation. The
formal no-slip flow obtained by setting suction pressure to zero is likewise
**not a physical upper bound** on a rarefied passage.

Reproduce with:

```
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.slit_tail.slip_report
.venv/bin/python -m investigations.slit_tail.passage_run --factor 4 --output /tmp/passage4-new
.venv/bin/python -m pytest -q tests/test_slip_comparison.py
```
