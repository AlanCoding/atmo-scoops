# Plate resistance coupled to achievable compressor flow

This is an unchanged-hardware comparison against the corrected-blade-count
reference. The accepted default remains the named `power_only` approximation.
The optional `pressure` mode now supports parallel plates and solves suction
pressure, compressor head/flow response and motor limit simultaneously.

For the declared low-Mach isothermal continuum slit,

```
p_up² − p_suction² = C1 mdot + C2 mdot²
C1 = 24 μ L R T / (A_open gap²)
C2 = K_restarts R T / A_open²
```

The physical channel gap and full rack depth determine resistance. The existing
row-entry K screen is retained explicitly; no new empirical fit is asserted.
The [independent channel benchmark](../channel_hydraulics/README.md) derives
this relation and compares it against spatial integration. The suction solver
intersects it with the existing real-gas compressor work, speed, shutoff head,
cutoff pressure and finite motor capacity. Pressure loss therefore reduces
achievable flow and raises work. It is not an unlimited electrical surcharge
added after prescribing the flow.

The root is solved in bounded suction-pressure coordinates. A positive inverse
of the quadratic pressure relation avoids cancellation, and root callbacks reuse
only exactly identical evaluations within one operating point. Tests compare
against an independent mass-coordinate root over 60 points. No flow is retained
at an impossible negative suction pressure.

**The heat-transfer model is unchanged.** In particular, the provisional
smaller effective thermal spacing is still credited. This comparison cannot
validate that credit, resolve reacting flow, or qualify the compressor map.
The no-slip slit screen is reported only where Kn<0.01, Mach<0.3 and Re<1000;
entry development remains a separate concern. Low-pressure tails outside this
domain remain unqualified, not automatically assigned free slip-flow benefits.

## Numerical attempts are part of the record

Every forward run has the original 300-second and 250,000-RHS budgets. The first
mass-coordinate attempt and a suction-coordinate attempt both timed out. The
latter's exact physical source is retained with its failed record. Precomputing
a derivative spline did not help this checkpoint because it uses direct HEOS.
Its repeat timeout is also retained. These are numerical outcomes, not physical
rejections, and no incomplete run supplies a payoff.

Profiling then identified repeated HEOS PT flashes. The
[property-evaluation investigation](../property_spline/README.md) validates a
faster inversion of the same HEOS pressure equation, with unchanged thermodynamic
accuracy and integration tolerances. Successful comparison results, if produced,
are summarized separately in `results.json`; a completed ODE alone does not mean
cycle closure or hardware validation.

## Reproduce

```
.venv/bin/python -m investigations.slit_cycle.run power_only --output-root /tmp/slit-new
.venv/bin/python -m investigations.slit_cycle.run pressure --output-root /tmp/slit-new
.venv/bin/python -m pytest -q tests/test_slit_coupling.py tests/test_channel_hydraulics.py
```

The runner refuses to overwrite completed evidence. Exact requests, model/source
hashes, outcome summaries and compact curves are retained; large full histories
are regenerable and ignored. Published v1.0.1 assets remain frozen.
