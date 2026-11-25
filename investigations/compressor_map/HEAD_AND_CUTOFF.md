# Head, displacement and the last few kilograms

The compressor's installed head is a capacity limit, not the work expended on
every kilogram. A bank can carry many rows primarily to retain throughput during
the dilute end of the pass. That makes cutoff policy part of its capital cost.
This calculation identifies that coupling; it does not calibrate a real stall
map or establish a lighter repeatable craft.

The subsequent [coupled replay](RESIZED_CYCLE.md) now restores the conservative
head/displacement candidate at 355.8784 days with a tighter check. Its aggressive
+240 s resizing instead hits receiver-fill and reserve-feed constraints. The
prescribed-history tables below retain their original screening meaning.

## A useful algebraic subproblem

The current provisional map at full rotor speed is

```
Q = S [1 - (w/H)^2]
S_required(H) = max_t { Q(t) / [1 - (w(t)/H)^2] }
```

Here `w` is actual shaft work per kilogram from the saved HEOS isentropic process
with efficiency, `H` is the bank head limit, and `S` is its installed suction
capacity. `Q` includes the existing ultimate-pressure/cutoff factors, so they
are not silently discarded. The maximum is taken over the complete saved flow
history, including dilute tails. Motor ratings remain unchanged. We enumerate
integer blade-row counts, recalculate modules/disks/cases/blades/spin energy, and
require module frontal footprints to fit at a declared 80% packing fraction.
That fraction is a layout allowance, not a manufactured support design.

For one operating point with structural mass proportional to `S H`, elementary
differentiation gives **H = sqrt(3) w and S = 1.5 Q**. This supplies an independent
test and explains why maximizing head or displacement separately is wasteful.
The real multi-time, discrete-row screen need not attain that simple optimum.

## Same prescribed pass, changed installed capacities

| Block | Original rows | Least-mass fitting rows | Original mass, t | Capacity-screen mass, t |
|---|---:|---:|---:|---:|
| 1 | 35 | 25 | 3,066.9 | 2,712.1 |
| 2 | 45 | 45 | 895.7 | 893.3 |
| 3 | 34 | 34 | 193.7 | 193.6 |
| 4 | 30 | 30 | 79.1 | 79.1 |

Block 1 exchanges head (940.5 to 689.1 kJ/kg) for displacement (27,352 to
33,810 m³/s). Its declared packed face occupies 563.5 m² of the 706.9 m² bore.
This is not a new forward solution: different spin inertia, stage length,
receiver occupancy, flow and temperatures must all be replayed before accepting
the apparent mass saving. In particular, **full-speed capacity is only a necessary
condition** when the rotor is still accelerating.

The binding block-1 demand occurs near +301 s at only **0.0148 kg/s**. Block 2's
largest shaft work occurs near +538 s at **5.8e-7 kg/s**. These low-throughput
demands help explain why a long tail can set the row count. The first-stage
low-Re efficiency gap remains unchanged; this is a trade inside the provisional
map, not evidence that an actual compressor can deliver it.

## What if residual pumping stops earlier?

This second **prescribed-history** screen excludes demand after a chosen time.
The mass column is the sum of four newly sized banks. The last column is flow
that the original final bank processed after that time; it is not a prediction
of fresh air lost after changing the coupled system.

| Stop after perigee | Sum of capacity-screen masses, t | Original final-bank throughput after stop, kg |
|---|---:|---:|
| +120 s | 2,903.4 | 334.604 |
| +180 s | 3,032.8 | 39.449 |
| +240 s | 3,370.8 | 3.565 |
| +300 s | 3,856.1 | 0.488 |
| Full original history | 3,878.0 | 0 |

Do not add excluded kilograms from successive blocks: they largely describe
the same gas moving through the train. Nor should these mass savings simply be
subtracted from the craft's payoff numerator while keeping its cycle unchanged.

## Actual forward test: original hardware, +240 s cutoff

We separately ran the full original hardware with `pump_stop_s=240`, including
the associated earlier vent/rack deployment. All hardware masses and package
volumes are identical. The source's other controls and initial inventories are
unchanged; one forward integration takes 101.4 seconds.

- Capture: **99.9348%**, passing the existing 99.9% target.
- New liquid: **3,626.45 kg**, versus 3,628.11 kg in the source.
- Reserve drift: **−1.902 kg total**, failing the tighter periodic species limit.
- Receiver fill residual: **+31.12 Pa**, within its 50 Pa band.
- No material, pressure, battery or feed-capacity path rejection.

The cycle therefore remains **unclosed**. Its 365.14-day arithmetic quotient is
not a new operating payoff. The unchanged-hardware test establishes that ending
the tail earlier can retain nearly all collection in this model; it does not
validate the resized banks from the preceding table. A bounded sizing subproblem
should include head, displacement, spin lead and cutoff together, then restore
inventories with fresh full-cycle checks. It should not use vanishing throughput
as an unexplained requirement for an arbitrarily large maximum pressure ratio.

## Evidence

`head_trade.py` produces [the exact capacity register](head_trade.json).
`cutoff_replay.py` produces the independent unchanged-hardware test under the
300-second/250,000-RHS limits. [The evidence manifest](cutoff_evidence.json)
records its source and compact output. The separate blade-count correction and
low-Re/system references remain in [the compressor dossier](README.md).
Issue #6 remains open for a supported physical map and coupled sizing.
