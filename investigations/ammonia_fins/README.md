# Fixed ammonia-cooled fins: calculation and validation

The [main v1.0.2 design/publication document](../../docs/V1_0_2.md) owns the
architecture, current numerical tables, illustrations and publication narrative.
This page owns calculation method and numerical evidence. It consolidates the
former `RESULTS.md`, `REVIEW.md` and `SHARED.md`; earlier inputs/results remain
available as compact numerical provenance and in Git history.

The selected release dimensions are **9 m outside diameter × 540 m length**.
Front SiC still deploys; banks 2–5 are fixed 12 cm aluminum fins on ammonia
channels. There are **three deployed surface systems**: SiC, solar and one
shared radiator assembly. The [component dossier](../../modeling/metal_coolers/AMMONIA_FINS.md)
defines the heat-transfer, real-fluid, hydraulic, structural and phase assumptions.

## Current result and acceptance

The authoritative numerical source is identified in
[publication.json](publication.json) and in the generated reference section of
the [version document](../../docs/V1_0_2.md). That source must pass the complete
one-cycle physical acceptance checks; a successful optimizer status alone is
insufficient. Operating-orbit payoff excludes product export/circularization.
The full history is regenerated locally, not committed.

The current free-apogee search record is [orbit_termination.json](orbit_termination.json).
Its [tighter replay](orbit_validation.json) passes at **415.40036 days**,
**1,314.326 km apogee** and **83.906 km perigee**. The payoff change on refinement
is +0.000626 day; largest fin-cell recurrence error is 0.45079 K and largest
coolant error 0.08848 K. The replay takes 228.57 s. All original physical gates
pass, including the battery recurrence band (−99.924 MJ), and no scalar or
numerical step bound is hit. [Campaign details](#free-apogee-campaign) distinguish
the complete runtime from the final warm-start solve.

The archived fixed-apogee record is [release_termination.json](release_termination.json).
It separately records solver success, equality/inequality residuals, numerical
step-bound hits and the forward-cycle budget. [release_trace.json](release_trace.json)
contains compact trial coordinates and outcomes. None of these is a global
optimality certificate. Length is now a selected requirement, not a searched
coordinate or a demonstrated material/drag optimum.

That earlier fixed-apogee solve **terminated successfully in three major iterations** at
**452.66560 operating-orbit days** on the nominal six-cell discretization.
It visited 27 points (26 new integrations) in **30.80 minutes**. The selected
cycle took **196.6 s**, passed the physical gates and tighter search buffers,
and hit no numerical step bound. Independent half-step probes changed the
downstream-metal and radiator thermal slopes by **0.33% and 2.31%**, respectively.
The [tighter replay](release_validation.json) supplies the final publication
value; solver termination and discretization validation are separate checks.

## Subsystem sizing and coupled evaluation

1. `subsystem.py` solves four small thermal allocation problems with prescribed
   gas heat and a 10% allowance. Variables are metal inventory, radiator area
   and additional reservoir inventory. Compact `forcing.npz`/`forcing.json`
   preserve the forcing. `allocation.json` freezes relative allocations.
2. `run.build` compiles the entire vehicle and the four circuits before the
   orbit. Bank metal mass and radiator area retain independent overall scales.
   Local fluid fills tubes; remote fluid fills headers, trunks and panels.
   No extra ballast liquid was selected by the subsystem solves, which does
   **not** mean zero coolant inventory or zero compensation-vessel volume.
3. `run.evaluate` integrates **one forward orbit**. Gas, compressor work, thrust
   feed, liquid production, finite radial fin conduction, local/remote ammonia,
   nonlinear radiation, battery and warm-buffer states evolve together. It
   includes the explicit initial coolant state and aft-bank thermal offset.
4. `optimize.py` uses `release.py` for eight-coordinate SLSQP at fixed 540 m,
   including apogee. The archived fixed-orbit solve used seven coordinates. Fresh
   finite-difference Jacobians replace the old stale/secant response. Value
   evaluations cannot modify a Jacobian during a line search. Scaled local step
   bounds limit extrapolation; hitting one requires recentering and is reported
   separately from a physical bound. Independent half-step probes check thermal
   slope sensitivity. Each integration has a 400 s wall cap; the entire search
   has a declared forward-cycle budget.
5. The selected cycle is replayed with tighter time tolerances and ten radial
   cells. `layout.py` checks stowed boxes and deployment endpoints against paid
   routes. `publication.py` produces budgets, axial mass and figures from the
   same accepted trajectory. `scale.py` draws that exact geometry.

The equality-equivalent search objective uses `new liquid + change in reserve`
off closure, preventing borrowed preloaded propellant from masquerading as
production. The published objective uses **new useful liquid only**. Exact
reserve recurrence makes these objectives identical. Redundant scalar
linearizations implied by exact receiver/reserve equalities are omitted;
original physical acceptance tests and species-composition residuals remain.

## Numerical diagnosis and repair

The earlier wider search stopped after eight integrations, all successful in
180–204 s. Its poor progress was traced to an inaccurate response matrix rather
than failed fluid-property evaluation. A measured +2.327% radiator-area probe
showed bank-2 outer-cell drift changing by −0.04914 K, versus −0.25995 K predicted
by the old secant matrix. Remote-coolant drift changed by −0.00154 K, versus
−0.07460 K predicted. See [diagnostic.json](diagnostic.json) and `diagnose.py`.

The old `search.py` remains to reproduce the earlier bounded 453.02-day result;
its optional secant-updating path is **not** the release optimizer. New searches
use `release.py`, with fresh local sensitivities and immutable line-search
Jacobian values. A budget stop, failed slope check, physical rejection and solver
convergence are recorded as different outcomes. Failed or incomplete trials do
not replace a validated reference simply because their diagnostic payoff is lower.

Fresh derivatives alone exposed a second conditioning issue. At an infeasible
trial, a full correction reduced the sum of normalized inequality violations
from 22.14 to 4.41, but SLSQP's line search shortened it to a point still at 17.87.
The integrations remained finite and reproducible. The numerical record is
[release_diagnosis.json](release_diagnosis.json).

The release solver therefore uses smaller local step bounds and an explicitly
feasibility-restoring objective extension:

\[
\Phi(x)=F_{\rm balanced}(x)/10+
0.1\left[\|h(x)\|^2+\|\min(g(x),0)\|^2\right].
\]

Here `h=0` and `g≥0` are the *same* normalized equalities and inequalities still
passed to constrained SLSQP. The added term and its gradient vanish on the
feasible set, preserving its objective and constrained stationary points. It
makes actual off-closure thermal violations costly during line search; it does
not relax acceptance or credit warm carry-over. A unit test checks the analytic
chain-rule gradient against independent finite differences. The saved
[feasible start](release_start.json) is an explicit one-cycle checkpoint, not
hidden cycling of a candidate until it closes. Cached probes are keyed by
coordinates and equation/configuration identity; scratch histories remain local.

## Runtime and restored apogee coordinate

The 30.80-minute release solve contained only three major iterations. It made
26 new forward integrations, plus its saved starting point:

| Work | New cycles | Approximate wall minutes |
|---|---:|---:|
| Three fresh outer Jacobians, seven directions each | 21 | 16.6 |
| Independent half-step checks | 2 | 3.3 |
| Actual constrained trial steps | 3 | 10.1 |
| Setup, output and remaining overhead | — | 0.8 |

The derivative batches were already parallel. Their wall estimate is the slowest
cycle in each batch, not the sum of seven concurrently running cycles.
[performance.json](performance.json) preserves the timing breakdown.

There are **two different Jacobians** here. The outer one maps design coordinates
to payoff and closure. Inside each orbit, the adaptive BDF integrator also builds
a state Jacobian. The profile found **1,819 internal rebuilds**, **152,448 solver
RHS evaluations**, and 2.74 million fin-state decodes in one cycle. Internal
Jacobian construction occupied 192 of 327 profiled integration seconds. These
profiled times include instrumentation overhead; they are not compared directly
to unprofiled wall times, and nested costs must not be added together.

Bounded exact-key caches now reuse identical gas caloric states, compression
work, fin temperatures and radiator calculations. Keys retain exact floating
values/bytes, including every finite-difference perturbation. Composition and
the compressor-property mode participate in the keys; geometry-dependent caches
reset at hardware compilation. There is no temperature rounding, reduced state
resolution or relaxed tolerance. The nominal cycle measured **138.43 s versus
196.58 s previously**: **1.42× throughput / 29.6% less wall time**. Accepted times,
all histories, inventories, ledgers, audits, closure and payoff matched exactly,
including the same 16,857 history points and 1,819 internal Jacobians.
The tests independently check tiny perturbations and mutable-array safety.

Probe runs now keep compact numerical evidence instead of serializing full
trajectories to disk. The integration still computes and checks all accepted-state
histories; this removes output cost, not physical acceptance checks. The selected
point can still be replayed with a full history. Alternative fixed-Jacobian BDF
and LSODA experiments did not produce a validated improvement and were not
adopted. The stable adaptive BDF integrator and fresh, immutable outer Jacobians
remain in use. The free-apogee campaign below measures the complete outer search;
the isolated cycle speedup does not imply a return to the older 90-second search.

The larger remaining speed opportunity is the internal Jacobian: calculate
component derivative blocks and exploit exact dependencies so that perturbing
a fin cell does not repeat all gas/compressor calculations. Such a replacement
needs directional-derivative comparisons across power-allocation/control
branches, unchanged conservation tests and a tight-cycle replay. This checkpoint
implements the measured exact-cache improvement; it does not claim that further
Jacobian work is already complete.

### Apogee belongs in the primary vector

The fixed 2,000 km apogee came from `starship_length.BASE`, through the inherited
sizing builders. It was not chosen by the ammonia release optimization. Omitting
it was a scope error, not a physical constraint or a consequence of choosing
540 m length.

The primary command is now **`python -m investigations.ammonia_fins.optimize`**.
Its vector is the seven release coordinates **plus apogee in km**; length stays
fixed. The declared apogee search bounds are 1,000–10,000 km, with an initial
±100 km numerical trust interval that must be recentered if hit. These bounds
are scope limits, not survivability claims. Each candidate rematches perigee to
its incident batch, recompiles reboost/power ratings, evolves the changed eclipse
and deployment histories, and scales the processing window with available coast.
Existing installed-capacity/batch laws remain explicit; no implicit mass savings
are credited for resizing the solar or cryogenic plant with apogee.

[apogee_probe.json](apogee_probe.json) contains actual forward probes at 2,000,
2,002.5 and 2,005 km. All pass physical gates and retain about 99.988% admission.
Thermal slope estimates at 5 and 2.5 km differ by **0.0895%**. At unchanged hardware
coordinates, +5 km changes diagnostic payoff from 452.66560 to 452.91058 days.
The equality-balanced objective slope is **+0.05560 day/km**; the trial reserve
and receiver residuals also change. Those residuals must be corrected by the
coupled solve. These probes establish a responsive, locally well-behaved
coordinate, **not** a new apogee optimum. The campaign below separately records
the subsequent constrained search and its publication acceptance status.

```bash
# Bounded reference timing; full histories and profiles remain ignored/local.
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.performance benchmark --label cached
# Reproduce the orbit probes and current-equation feasible seed.
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.performance apogee
# Primary eight-coordinate constrained search from the original orbit seed.
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.optimize
```

The older `release.py` default remains a seven-coordinate historical driver.
Both drivers use the same forward equations and constrained-search implementation;
separate output prefixes prevent overwriting the accepted fixed-apogee evidence.

### Free-apogee campaign

The [final continuation](orbit_termination.json) **converged in two major
iterations**, with no numerical step-bound hits: **1,314.326 km apogee and
415.39973 operating-orbit days** on the nominal six-cell grid. The starting
cycle was the explicitly saved feasible state below; no hidden cycling was
used. Independent half-step thermal slope changes were **0.362%, 1.873% and
0.190%** for downstream metal, radiator area and apogee. Nominal atmospheric
admission is **99.98485%**. The battery ends 99.931 MJ below its initial energy,
inside the existing 100 MJ recurrence band; it is near that band's boundary,
not exactly recharged to the last joule. This is a local constrained optimum
within the declared sizing family, not a global certificate.

[Total search accounting](orbit_campaign.json): approximately **138.4 minutes**
and **155 new integrations** across all four attempts. The last continuation
alone took **15.48 minutes**, with 21 new integrations and one cached seed;
the final nominal orbit took **149.73 s**. The interrupted attempt's 12.41-minute
entry is an upper timing estimate including observation/setup delay. The
tighter replay, tests and figure generation are additional. Reporting only the
last 15.48 minutes would hide most of the work needed to reach this result.

Length remains exactly 540 m and diameter 9 m. No integration tolerance,
acceptance gate, fin resolution, thermal model or physical bound was relaxed.
The nominal orbit uses six radial fin cells and adaptive BDF; the publication
gate additionally requires a tighter ten-cell replay. Eight derivative workers
avoid splitting the eight-coordinate Jacobian into two waves.

The initial ±100 km numerical apogee window produced successful local solves
at 1,900 and 1,800 km, both on that artificial window. The continuation used
`--apogee-window-km 1000` while retaining the physical 1,000–10,000 km bounds
and the same finite-difference step. This changes search reach, not physics.
The [narrow-run termination](orbit_narrow_termination.json),
[interrupted attempt](orbit_interruption.json) and
[budget-limited continuation](orbit_budget_termination.json) retain the full
runtime accounting. One attempt ended with SIGTERM; its source was not
established, and no solver or integration exception preceded it.

The lower-apogee constraint is battery recovery with the installed solar-sizing
law. A 1,000 km trial left approximately 4.35 MWh unrecharged and is rejected.
Above that failure region, charge saturation makes the terminal-energy
derivative small; SLSQP repeatedly proposed too large a decrease in apogee and
had to shorten its step. These are completed, physically rejected integrations,
not failures of the differential-equation solver. The 80-point continuation
ended on a fully checked 1,316.663 km / 415.54766-day candidate; reaching its
evaluation budget did not establish stationarity. Its explicit one-cycle state
is [orbit_finish_seed.json](orbit_finish_seed.json).

The existing eclipse forcing is sampled at 2,401 orbital nodes. A
[geometry-only resolution screen](orbit_illumination.json) compares it with the
exact shadow duration for the same two-dimensional point-Sun geometry. Near
the candidate it differs by up to about 2.4 s, equivalent to about 173 MJ of
available sunlight. That is **not** a calculated battery error: curtailment,
charge limits and load timing intervene. The ten-cell/tighter-time replay still
uses this forcing grid, so it cannot validate shadow timing. Report apogee as a
rough 1,300 km engineering result, not a kilometer-accurate physical optimum.
An event-resolved eclipse boundary is a separate refinement; this campaign
does not change forcing midway through a cached search.

```bash
# Reproduce the final constrained continuation from its checked one-cycle seed.
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.optimize --base orbit_finish_seed.json --apogee-window-km 1000 --workers 8 --budget 40 --max-stages 2
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.validate --label orbit
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.performance search
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.performance lighting
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.scale --source orbit_tight10 --release
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.publication --source orbit_tight10
```

To start again from the original 2,000 km checkpoint, use `speed_seed.json`
instead. That is a different, longer search; the 15.48-minute result above is
explicitly the final warm start, not a predicted cold-start runtime.

## Shared radiator accounting

One mechanical field carries thermally isolated zones:

\[
 A_{\rm shared}=A_{\rm plant}+\sum_j A_{{\rm fin},j},\qquad
 \dot Q_{\rm shared}=\dot Q_{\rm plant}(T,A)+\sum_j\dot Q_j(T_j,A_j).
\]

The assembly does not require equal coolant temperatures. No area rejects two
independent loads at once. Existing mass/volume allowances remain, without a
speculative sharing credit. Explicit ammonia physics is used in the fin circuits;
the plant-side zone remains the existing aggregate buffer/radiator approximation.

At the previous fixed coordinates, the shared assembly changed tight-replay
payoff from **453.01780 to 453.03148 days**: +0.01368 day, about 19.7 minutes.
Dry mass remained 2,433,648.33 kg. The change comes from common deployment timing,
not a new heat-pump penalty. The 7,082.66 m² field paid 250 m carrier travel plus
84.16 m unfolding, or 33.42 s each way at 10 m/s. No radiation was credited during
carrier travel. Exact comparison: [shared_report_tight.json](shared_report_tight.json)
and [shared_validation.json](shared_validation.json). These are historical
fixed-design comparison values; the main version document owns the release values.

## Physical packing and accounting limits

`layout.py` checks individual stowed boxes around the narrowed receiver plus
intact coast-compressor modules in a forward bay. Expansion compensators are
split into small spheres; their bounding-box voids are charged. At a
pressure-controlled wall gauge, subdivision preserves the PV-proportional wall
mass. The fixed allowance is not resized invisibly to rescue an oversized box.

The annular installation factor and growth space are distinct. The physical
coolant inventory, tube/header/trunk walls, supports, pumps, pressure vessels,
radiator area, mechanisms and local gas displacement are charged. Removed
extraction mechanisms are not charged again. Published envelope volume includes
the main gas receiver and valve reserve, not only their feed hardware.

The deployed endpoint construction has one radiator field between the hull and
solar wings. It checks nonoverlap and routes against the paid 250 m carrier and
150 m one-way coolant trunk allowances. This is an endpoint/package construction,
not a support, view-factor or full deployment-kinematics qualification. The CM
register uses explicit axial envelopes and proportional contingency; it does not
establish aerodynamic or inlet-shock stability.

## Reproduction

The following commands reproduce the **fixed-apogee publication checkpoint at
commit `2b33fc5`**, from the repository root using its local virtual environment.
The current equations have a different provenance hash because of the exact
caches, despite identical reference trajectories. For a current-equation search,
use the `performance apogee` and `optimize` commands above; do not relabel an old
seed's equation hash to bypass validation.

```bash
# Optional: reproduce subsystem allocation and the earlier comparison.
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.subsystem
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.shared --tight
# Bounded release optimization; parallel probes need local multiprocessing.
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.release
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.validate
# Figures and tables from the source named by publication.json:
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.scale --source release_tight10 --release
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.ammonia_fins.publication --source release_tight10
```

The selected compact cycle contains the exact coordinates, loop configuration,
allocation, resolution and equation hash. Reproduce it with `run.evaluate` or
`run.py --x ... --loop ... --allocation ... --nodes 10 --tight`, using those saved
values. Every candidate is one forward cycle; no hidden warm-up iterations.
Full trajectories, Jacobian scratch records and process logs stay under ignored
`.local-artifacts/ammonia_fins/`. Only compact accepted evidence, reproducible
inputs, scripts and selected publication assets belong in Git.

The fresh-derivative search deliberately costs more than the earlier reduced/linear-response searches: one Jacobian requires seven independent full cycles for the archived solve, or eight with apogee restored. The termination record distinguishes visited points from new integrations and records this invocation’s wall time; previously cached work is not new computation. Per-cycle and tighter-replay times are recorded in the validation report.

Repository validation for this checkpoint: **543 tests passed**, plus all
**8 cycle-resolution/conservation audit cases** and the Kepler energy/angular-
momentum checks. Regression coverage includes immutable line-search derivatives,
the feasibility-cost gradient, source identity, additive mass/volume budgets,
electrical reconciliation and the axial CM calculation.
