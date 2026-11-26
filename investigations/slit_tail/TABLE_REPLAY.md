# Pressure-coupled plates: a completed tighter replay

The pressure-coupled plate calculation now completes both nominal and tighter
whole-cycle integrations within the unchanged **300-second / 250,000-RHS** caps.
The change is selection of the existing **HEOS interpolation option**, not a
change to the hydraulic law, gas equation of state, hardware, capture requirement
or closure tolerance. The previous direct-property failures remain archived.

The result remains physically infeasible on the original hardware: **89.8039%
capture**, an underfilled receiver and roughly **313 kg** loss from the
preloaded propulsion reserve. The 411.53-day arithmetic quotient is consequently
not a repeatable mass payoff. Finishing the calculation establishes a useful
sizing starting point; it does not eliminate that deficit.

## Property approximation and numerical checks

`compression_model=HEOS_table` interpolates real-mixture enthalpy and entropy,
then solves the same isentropic entropy target before applying efficiency.
The fixed molecular composition is unchanged. Outside the table domain the
existing direct-property/high-temperature continuation remains in force. This
does not substitute constant heat capacity, an ideal compression exponent or
an empirical compressor-efficiency fit.

On **546 independently sampled** in-domain compression states, work differs
from direct HEOS by at most **6.90e−8 relative**, or **0.0875 J/kg** absolute.
Finite-difference sensitivity to log inlet pressure differs by at most 6.02e−8
relative. These are sampled numerical checks, not a uniform mathematical error
certificate. The [validation register](table_validation.json) retains bounds,
random seed, worst cases, property-data hash and software versions.

| Same installed hardware | rtol | Time, s | RHS calls | Capture | New liquid, kg |
|---|---:|---:|---:|---:|---:|
| Earlier direct HEOS | 1e−8 | 272.4 | 148,230 | 89.8039048% | 3,217.610773 |
| Interpolated HEOS | 1e−8 | 208.6 | 147,229 | 89.8039043% | 3,217.610746 |
| Interpolated HEOS, tighter | 2e−9 | 283.4 | 191,260 | 89.8039035% | 3,217.610305 |

The same-tolerance direct/table difference is **0.0000268 kg** of product.
Tightening integration changes product by **0.000441 kg**, capture fraction by
8.0e−9 and shaft energy by 0.000325 MJ. Species conservation residuals are below
4.6e−11 kg; whole-cycle energy residuals are below 6e−9 MJ. Each request has one
forward integration and the original physical initial state. There is no hidden
cycle iteration or restart from a favorable tail snapshot.

Timings are machine/load dependent and leave little margin in the tighter case.
This makes a small, deliberately bounded sizing experiment reasonable. It does
not justify launching an unbounded high-dimensional search. The final portion
of the tighter run overlapped a second bounded sizing trial; no more than two
heavy integrations ran concurrently.

## What the resolved pressure law is saying

At the first bank's own sampled peak, flow is **40.37 kg/s**, chamber pressure
**450.48 Pa**, and rack pressure drop **14.98%** of that pressure. Suction loss
changes the density presented to the compressor as well as its work. It cannot
be represented solely as a small addition to total spacecraft electricity.

That point has Re **93.44**, Kn **0.00205** and Mach **0.0647** under the stated
plate conventions. Approximately **6.45%** of first-rack processed mass lies
outside the adopted no-slip/low-Mach screening domain over the complete pass.
Rarefied tails and the provisional effective thermal gap therefore remain
physical qualifications in issue #5, even after a tighter numerical replay.

The [channel benchmark](../channel_hydraulics/README.md) estimates that the old
peak state needs about 25% more first-bank displacement to retain its former
flow. A separate **30% first-bank displacement and motor** trial tests that
direction without weakening resistance. Motor scaling preserves approximately
the original spin-up power per installed rotor; module count, blades, disk mass,
rotor energy and actual package geometry are recompiled. Head, downstream banks,
racks, orbit and the installed solar/battery/thermal systems stay fixed. Initial
reserve preload and receiver fill target receive only the documented inverse-
receiver-volume first guess; actual closure is still tested.

Exact sizing outcomes and any failed constraints belong in
[the generated comparison](table_results.json). A trial is not promoted to
payoff merely because its capture improves.

The 30% trial completes in **210.7 s** and improves capture only to **93.4833%**.
Dry mass grows from 17,983.71 to **19,134.15 t**; the reserve still ends
**201.97 kg** below its initial inventory. Its receiver misses the fill target
by more than its allowed tolerance. The 418.26-day quotient remains **invalid
as a repeat-cycle payoff**. No closure tolerance is loosened to accept it.

[The flow/pressure histories](table_capture.png) locate the deficit. At perigee,
the enlarged bank admits all 41.25 kg/s. At +60 s, incident flow is 27.92 kg/s
but admission is only **25.60 kg/s**, while first-chamber gas remains at
**924 K** and pressure nearly matches the available atmospheric support.
The corresponding power-only reference admitted the full stream at 941 K.
Thus comparing only peak flow or total cycle electricity misses the late-pass
suction penalty. A further trial should trade passage resistance, cooling and
stage head/displacement together, and establish the rarefied-tail boundary;
blindly scaling the first bank is not an established route to full capture.

The follow-on [slip and passage study](SLIP.md) checks the rarefaction correction
and a volume-paid geometry change before further compressor sizing.

## Reproduction and source preservation

```
.venv/bin/python -m investigations.slit_tail.table_validate
.venv/bin/python -m investigations.slit_tail.table_run --output-root /tmp/slit-table-new
.venv/bin/python -m investigations.slit_tail.table_run --rtol 2e-9 --output-root /tmp/slit-table-new
.venv/bin/python -m investigations.slit_tail.table_run --front-scale 1.3 --output-root /tmp/slit-table-new
.venv/bin/python -m pytest -q tests/test_slit_table.py tests/test_slit_coupling.py tests/test_channel_hydraulics.py
```

The [evidence registry](table_evidence.json) identifies the exact primary source,
HEOS table, inputs, summaries and compact histories. Full cycle histories are
regenerable ignored artifacts. Publication figures and v1.0.1 remain frozen;
the default compression mode is not silently changed.
