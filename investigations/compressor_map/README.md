# Compressor module scale versus low-Re blade losses

Shrinking compressor modules saves material in the present geometric mass model,
but it also reduces blade-chord Reynolds number. Those cannot be treated as
independent benefits. This component calculation uses the corrected blade-count
hardware and the **restored approximately 365-day cycle's saved inlet states**.
It does not introduce an efficiency or surge map into the primary simulation.

## Four blocks see very different inlet conditions

Each row below is sampled at that block's own peak mass flow, approximately
41.2 kg/s; the times need not coincide. The actual velocity through the installed
annulus is calculated from mass flow and real-gas density. Rotor speed is the
nominal design speed for this screen.

| Block | Inlet pressure, Pa | Inlet temperature, K | Rotor-chord Re at 0.5 m modules | Corrected installed mass at 0.5 m, t |
|---|---:|---:|---:|---:|
| 1 | 412.85 | 874.46 | 723 | 3,066.9 |
| 2 | 840.30 | 423.26 | 5,043 | 895.7 |
| 3 | 2,814.97 | 398.82 | 18,757 | 193.7 |
| 4 | 6,602.74 | 383.55 | 47,120 | 79.1 |

The mass model holds bank suction volume, head and motor rating fixed while
changing parallel module diameter. Rows, module count, disks, cases, blades and
spin energy are all recalculated. It does not merely multiply mass by diameter.

## An independent attached-blade dissipation screen

For a smooth blade face at relative speed W, a laminar zero-pressure-gradient
analogy gives mean Cf=1.328/sqrt(Re_c). Two wetted faces of N blades have area
ratio a=2 N c span/A_annulus. The corresponding dissipation per unit throughflow
is `e_loss = 0.5 Cf W³ a/C_axial`. A second stator contribution assumes zero
swirl and axial speed; that is explicitly favorable to the stator. Compare the
sum with an assumed useful row head `loading × U_mean²`.

The quantity `head/(head + e_loss)` below is an **attached-surface dissipation
ratio**, not measured isentropic compressor efficiency or a rigorous bound.
Adverse pressure gradients, turning, tip clearance, wakes, stall, compressibility
and rarefaction are omitted. Using a flat wall to estimate a blade's viscous
scale is an engineering diagnostic, not a qualified cascade calculation.

| Module diameter cap | First-bank mass, t | First-bank chord Re | Attached-surface ratio |
|---|---:|---:|---:|
| 0.25 m | 1,742.4 | 362 | 0.535 |
| 0.5 m | 3,066.9 | 723 | 0.619 |
| 1 m | 5,713.4 | 1,446 | 0.697 |
| 2 m | 10,975.1 | 2,882 | 0.764 |

At 0.5 m, blocks 2–4 give ratios 0.815, 0.895 and 0.932. This supports separate
stage treatment: a single ordinary 75% efficiency cannot be justified merely
by the last compressor's much denser inlet. Nor should the first block be given
an arbitrary small-module mass credit without paying its aerodynamic cost.

The empirical blade-volume factor assumes thickness scales with chord. Very
large hollow fans and very small manufactured modules need different structural
and minimum-gauge treatment. This study therefore does not establish an optimum
module diameter. The original single-large-fan idea remains a distinct detailed
structural trade, rather than being excluded by extrapolating this coefficient.

## What the comparable literature can establish

The [system comparisons](../../modeling/compressor/COMPARABLE_SYSTEMS.md) retain
Roots, molecular-pump, centrifugal-package and NASA stagewise structural anchors
with inlet-state and hardware-boundary differences explicit. Their mass/Q values
cannot be averaged into a universal low-pressure compressor coefficient.

[NACA RM E9G11](https://ntrs.nasa.gov/api/citations/19930085932/downloads/19930085932.pdf)
reports axial-compressor performance degradation between chord Reynolds numbers
approximately 205,000 and 65,000. That evidence supports checking a Reynolds
penalty, but its tested lower end is still about ninety times our first-bank
value. It cannot calibrate a specific efficiency at Re=723. A low-pressure
pump's stated ultimate vacuum likewise does not establish throughput and head
at these mass fluxes.

For a usable component map, retain independent inputs of inlet state, corrected
flow, corrected speed and pressure ratio; delimit surge/stall and temperature
ranges, then interpolate within measured or resolved cascade data. Variable
blade pitch would index another map family. Rack plate pitch is unrelated to
blade stagger/pitch. No invented pitch authority or unlimited low-pressure head
is credited here.

## Reproduction and current disposition

`.venv/bin/python -m investigations.compressor_map.run` produces
[the full bank/module register](results.json), including real-gas properties,
actual face velocities, relative Mach, pitch Knudsen number, spin energy and
saved per-bank compression energy. Tests verify that reducing module diameter
changes mass and Re in opposite directions, and that changing gas density
changes viscous losses without changing already-installed metal.

Issue #6 remains open for a supported off-design map and its coupled replay.
The actionable result is a quantified mass/aerodynamics trade and a first-stage
validity gap; this screen does not silently convert that gap into a new payoff.

The [head/displacement and cutoff study](HEAD_AND_CUTOFF.md) now also separates
the installed head limit from actual work per kilogram. A prescribed-history
capacity screen and an independent unchanged-hardware +240 s cutoff replay
identify the cost of dilute residual pumping. The subsequent
[coupled resizing replay](RESIZED_CYCLE.md) restores the conservative full-window
proposal to periodicity at 355.8784 days with a tighter replay; the aggressive
240 s resized candidate fails feed and closure. Physical map calibration remains
open for both.

The [row-area contour study](CONTOUR.md) now separates those banks' many serial
rows. Accounting for density rise throughout the saved pass suggests a 1,177 t
mass reduction while retaining original accessory and motor allocations. This
is a geometric proposal; changed spin energy, storage geometry and gas response
have not yet been credited in a new coupled payoff.
