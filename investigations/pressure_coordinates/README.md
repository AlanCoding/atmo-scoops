# A pressure target is not yet a pressure-sizing design variable

This code-level and static-hardware finding is a prerequisite for issue #22.
It explains why widening the existing pressure coordinate alone cannot implement
the desired pressure–collection–capital trade. It does not invalidate the previous
scoped constrained result or introduce new payoff numbers.

The current cycle uses `receiver_fill_Pa` only to compute the final acceptance
residual `max(P_receiver(t)) - receiver_fill_Pa`. There is no pressure-target term
in the flow controller or gas energy balance. Actual pressure is an integrated
state, determined by inventory, temperature and volume. If the target is free,
that residual can be made zero simply by setting the target to the simulated
peak. This is a redundant acceptance coordinate, not a way to command more gas.

The reduced optimizer also scales the receiver/reserve structural rating with
the target, so the coordinate is not economically cost-free: it adds vessel mass.
But at otherwise fixed inputs it does not resize suction capacity, head, motor
power or collection. Existing shell thickness changes do not reduce fluid volume.
That displacement omission needs correction before the pressure-sizing search.

## Direct check at the current selected design

| Target multiplier | Target pressure | Receiver gas volume | Dive compressor mass | Total dry mass |
|---|---:|---:|---:|---:|
| 1.0 | 5,718.75 Pa | 73,589.51 m³ | 922.21 t | 13,514.16 t |
| 1.1 | 6,290.62 Pa | 73,589.51 m³ | 922.21 t | 13,530.00 t |
| 2.0 | 11,437.49 Pa | 73,589.51 m³ | 922.21 t | 13,672.58 t |

`screen.py` asserts identical forcing, fluid geometry, compressor banks, installed
packages and required thrust power. This is a cheap static check, not three new
transient integrations. Ratings and acceptance margins differ; rows 2–3 are not
claimed feasible operating designs. Reproduce with:

```sh
PYTHONPATH=. .venv/bin/python investigations/pressure_coordinates/screen.py
```

## Required interpretation for the next search

Use a desired batch or working fill state to size the equipment. Derive a candidate
perigee from the incident atmospheric column and size compressor throughput/head,
thermal inventory and structure consistently. Keep actual pressure as a state.
Require the forward cycle to establish complete collection, feed and periodic
closure. Do not independently prescribe all of volume, mass, temperature and
pressure. At a chosen equation of state only three of these are independent.

In particular, a receiver's peak inventory is not the captured batch: gas already
sent to the reserve/thrusters or onward processing must be counted. Raising the
target without changing the atmospheric supply cannot increase production. Nor
can matching the target after simulation establish available pump capacity.
This distinction is a physical parametrization issue, not numerical instability.

## Bounded column inversion implemented

`column.py` solves only the scalar atmospheric-column equation. It samples the
bracket for monotonicity, rejects unattainable requests, uses a bounded Brent root,
and changes only perigee in a copied input. It never integrates a thermal cycle.
This is completed foundational work for #2/#22, not the full coupled sizing issue.

At the current fixed diameter and 2,000 km apogee:

| Desired incident batch | Incident mass/orbit | Column-matched perigee |
|---|---:|---:|
| Reference | 6,993.95 kg | 85.09807 km |
| +10% | 7,693.34 kg | 84.54771 km |
| ×2 | 13,987.89 kg | 81.09347 km |

Each root used 19 cheap column/hardware evaluations, zero forward-cycle
integrations, and recovered the target to better than 0.003 grams. This numerical
precision is not atmosphere-model accuracy. Incident mass is not net useful liquid
and these lower altitudes are not established as survivable. The monotonicity check
uses the actual masses rather than differences against a possibly enormous target,
to avoid cancellation giving a false non-monotonicity report.

The [frozen-history duty-sizing calculation](DUTY_SIZING.md) now separates suction, head and motor responses and records the missing inward wall volume. It is a partial subsystem compiler; #22 remains open for coupled validation and constrained search.
