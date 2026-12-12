# v2 investigation: release, close pass and tether recapture

**Current direction: the paired system uses module exchange and a later return,
not a mandatory catch within 10–15 minutes.** The collector is intended to deploy
no arrays, radiators or racks. The mothership regenerates exchanged batteries,
thermal inventory/modules and product tanks. The circular multi-pass route still
retains autonomous collector thermal/power deployment.

The current explanation and late-return table are in the
[central publication draft](../../docs/publication/V2_TETHER_CONCEPTS.md#paired-elliptical-system-exchange-separate-pull-collect-retrieve).
`late_return.py` provides independent, small orbital calculations: a 1,000 t
collector proxy, fixed inherited drag pulse, release at −10 minutes, mother
perigee at least 200 km, and catch timing extended to apogee. At +49.23 minutes,
a 260 km release separation admits a 68.9 m/s encounter; allowing 438.7 km reduces
that to 33.3 m/s. A separate 48.1 km-distance encounter has zero instantaneous
relative velocity, but needs a 552 km release separation and is not stationkeeping.
These endpoint states do not establish their own push/reel preparation.

A 10-minute service allowance followed by passive drift on the selected mother's
orbit gives only 35.1 km separation from a 10 m/s relative push. Preparing a
release therefore needs explicit controlled payout/tension and potentially
mothership thrust. The next task is a service-to-service trajectory, not another
catch-only optimum. No new paired hardware mass or payoff is claimed.

Reproduce the compact results and checks without running the spacecraft optimizer:

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.v2_reel_capture.late_return
.venv/bin/python -m pytest -q tests/test_v2_late_return.py
```

[late_return_results.json](late_return_results.json) records exact states, accepted
and rejected local searches, altitude limits, forward/backward propagation checks
and the pusher sensitivity. The searches that did not meet shorter release caps
are not proofs of infeasibility. Motion in all examples is planar; a full orbit
with tether elasticity, cable recoil, load limits, service and mother propulsion
has not been solved. The inherited drag pulse does not respond to the perturbed
trajectory. Tight collector integration differs by about 2 cm.

Validation of this extension: **585 tests passed**; all eight cycle
resolution/conservation cases and the Kepler energy/angular-momentum audit passed.
Only compact endpoint results are stored; no full validation trajectories or
optimizer caches are added to source.

## Finite pusher, payout and reel preparation

The [publication's worked maneuver](../../docs/publication/V2_TETHER_CONCEPTS.md#mechanisms-and-a-worked-preparation-maneuver)
now includes an actual finite preparation arc, rather than specifying a release
velocity independently. This is a different, **10,000 km apogee** example:
2 km pusher stroke to 101 m/s, 50 minutes of drift, 100 kN tether loading from
−40.3 to −29.4 minutes, 83.906 km collector /220 km mother perigees, then a 1 km
pass at +101 minutes and 92 m/s. The pusher is demanding (0.129 g per equal
1,000 t craft); cable length peaks at 262 km, but inward reeling spans only
11 km. No small-pusher mechanical superiority is claimed from this result.

The isolated model integrates central gravity and action/reaction forces during
preparation. Kepler arcs cover free coasts, with a finite drag integration across
the pass. The atmosphere/capture/skin pulse is recalculated for each trial's
released osculating orbit, truncated at 900 km to remain inside the atmosphere
table. Density and flow feedback after the orbit is perturbed are not recalculated.
The nominal pressure/thermal design of the collector is not revalidated here.

Four shooting coordinates are initial CM perigee, initial separation angle,
pusher nominal speed and tension duration. Fixed choices are equal masses,
10,000 km CM apogee, 1 km initial center spacing, 2 km nominal pusher stroke,
50-minute free drift, and 100 kN tension. The four residuals target actual
collector perigee 83.906 km, mother perigee 220 km and a 1 km perpendicular
miss at the collector's post-drag apogee. This is a root solve for a reference,
not a payoff or global mechanical optimization.

The connected-work audit includes pusher and reel work; total angular momentum
is conserved during those internal-force phases. A finer forward replay does
not re-fit the initial state. Ideal capture payout is a separate continuation;
retrieval, service interfaces, station restoration and periodic closure remain
unsolved. The early-loading alternative is retained as a compact numerical
comparison, not a preferred architecture.

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.v2_reel_capture.paired_maneuver
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.v2_reel_capture.draw_maneuvers
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.v2_reel_capture.draw_paired_flight
.venv/bin/python -m pytest -q tests/test_v2_paired_maneuver.py
```

Reproduce the nonselected early-loading comparison:

```python
from investigations.v2_reel_capture import paired_maneuver as p
p.DRIFT_S = 600.
p.RELATIVE_PULL_ACCEL = .05
p.calculate([151.784, 5.069, 158.407, 3322.25], 'paired_early_pull_results.json')
```

Only compact endpoints/results are stored. The exploratory temporary searches
were not saved as flight designs. Both mechanism sketches and the scaled orbit
are in `images/`, as SVG and PNG.

Finite-maneuver validation: **588 tests passed**, plus all eight cycle
resolution/conservation cases and the Kepler audit. The selected 1 km return
miss changes by 0.13 m under tighter integration without retargeting. The source
files retain no full trajectory dumps; the five new SVG/PNG pairs total under 1 MB.

## Earlier 10–15-minute encounter investigation

The remainder retains the early-catch calculation and its reproducible comparison
figures. The **260 km /15-minute prograde-spin example** was selected within that
study: **391 m/s** reel-in, **130 m/s** encounter and **0.02 g** ideal controlled
payout. It is no longer the preferred timing requirement for the paired concept.
Its 2,436 t collector proxy differs from the later 1,000 t screening mass.

![Selected reference: loads versus drag and Kevlar mass](images/reference_loads.png)

[SVG](images/reference_loads.svg) · [PNG](images/reference_loads.png)

## Selected reference and publication material

<a id="selected-reference-for-a-conceptual-write-up"></a>

The selected 260 km /15-minute case, comparison with atmospheric acceleration,
Kevlar mass estimate and publication narrative now live in the
[central v2 publication draft](../../docs/publication/V2_TETHER_CONCEPTS.md).
The numerical investigation, alternative cases, equations, scripts and exact
results remain here.

Four standalone figures (generated together by `draw_reference.py`):

- **Release:** [SVG](images/260km_15min_release.svg) · [PNG](images/260km_15min_release.png).
- **Dive:** [SVG](images/260km_15min_dive.svg) · [PNG](images/260km_15min_dive.png).
- **Catch:** [SVG](images/260km_15min_catch.svg) · [PNG](images/260km_15min_catch.png).
- **Controlled payout:** [SVG](images/260km_15min_payout.svg) · [PNG](images/260km_15min_payout.png).

## Earlier counter-rotating comparison

With counter-rotation retained, the 15-minute example uses a 300 km tether
shortening at **490 m/s**, with **198 m/s** relative velocity at a 1 km pass. Its
mothership remains above **206 km**. A 10-minute example uses 450 km, **804 m/s**
reel-in and **388 m/s** relative velocity, remaining above **203 km**. These
remain comparison cases rather than the selected reference.

![Altitude and separation during the reel-in examples](images/reel_in_10_15_minutes.png)

[SVG](images/reel_in_10_15_minutes.svg) · [PNG](images/reel_in_10_15_minutes.png)

## Architectural intent and scope of the older calculation

The current paired/circular distinction is defined above and in the publication.
The following early calculation assumed that a short disconnected interval was
valuable for restoring electrical power. Swapping serviced modules now removes
that motivation for the paired route. The older free-flight calculation did not
simulate a preceding tidally connected ellipse, service, pusher departure or
periodic closure; its endpoint states should not be read as such a sequence.

## Boundary conditions and independent choices

| Quantity | Assumption in this study |
|---|---|
| Collector osculating orbit at release | 83.906 × 1,314.326 km |
| Reference orbital period | 98.75 min; approximately 49 min to apogee |
| Release epoch | 5 min before reference perigee |
| Collector inertial mass | 2,435.907 t, held constant; current v1.0.2 dry-mass proxy |
| Collector drag | Prescribed current-reference inlet momentum + skin pulse, approximately 6.98 MN·s |
| Mother drag / propulsion | Both omitted during the separated arc |
| Target miss distance | 1 km, perpendicular to relative velocity at closest approach |
| Mother minimum altitude | At least 200 km throughout release-to-encounter interval |
| Target encounter epoch | 10 or 15 min after reference perigee |
| Release geometry and motion | Tether length, angle, spin and shortening speed |
| Connected dynamics and capture | Ideal constant-tension payout is separate; prior connected history, engagement transients and cycle closure remain unsolved |

The collector endpoint is assigned the reference orbit. Changing the mother
endpoint position/velocity changes the pair's center-of-mass orbit. No instantaneous
kick or free velocity change at release is claimed. The preceding connected
trajectory must eventually produce these endpoint states using real forces.

The 200 km threshold is an imposed geometric screening criterion, not a drag-free
altitude. A large deployed array can still experience appreciable drag there.
The inherited drag pulse uses the primary model's atmosphere-relative speed
approximation; this is not a new three-dimensional sun-synchronous calculation.
Atmospheric-force feedback on the perturbed collector orbit is omitted. Changing
collector mass or mother drag requires retargeting, not copying these coefficients.

## Why the first radial-release example separated

A radial tether rotating with the instantaneous orbital angular rate has its
upper endpoint moving faster tangentially: Δv = ωℓ. That is not the velocity
relationship between two independent circular satellites. Tension supplies an
extra inward force to the upper endpoint and an outward force to the lower one.

The initial illustrative release assigned that instantaneous motion rather than
solving a passive barbell through the preceding ellipse. With 116 km radial
separation and release at −5 min, the upper endpoint starts about 145 m/s faster;
free-flight separation grows to about 208 km by +5 min. This demonstrates what
that assumed state does, not what an uncontrolled elliptical tether naturally does.

Gravity-gradient orientation can librate. Rotating once per orbit on average
does not determine the instantaneous spin near perigee. The total Earth-centered
angular momentum must be conserved absent drag/thrust, while the connected system
can exchange spin and orbital angular momentum. [NASA gravity-gradient analysis](https://ntrs.nasa.gov/api/citations/19710004530/downloads/19710004530.pdf).

For context, the drag-only perturbation of the present massive collector was
approximately 0.76 km behind and 0.35 km lower than its undisturbed path at +5 min.
That was a separate identical-initial-state comparison; its no-drag reference
was not the actual higher mothership. The existing derivation and data for this
early comparison remain local; the reproducible results below supersede it for
encounter targeting.

## Counter-rotation with zero reel speed

Changing spin and release orientation can make the two free paths approach again.
With a 216 km tether, zero reel speed and release five minutes before perigee,
the 40-minute example has:

- Mother initially 200 km outward and 81 km behind the collector; angle 22°
  behind the outward radial direction.
- Inertial counter-rotation of 2.984°/min, opposite the orbital direction.
- Mother initially 174 m/s slower tangentially than the collector.
- A 1 km close pass at +40 min, approximately 1,213 km altitude.
- Relative speed 159.5 m/s; mother minimum altitude approximately 199.4 km.

It narrowly misses a strict 200 km floor. The earlier discussion used rounded
altitudes; this case is retained as an illustration, not counted as satisfying
the new floor. The disconnected interval is 45 minutes, a large fraction of the
orbit. At encounter both bodies still move prograde, at 6.975 and 7.044 km/s.
Their relative velocity is 61 m/s forward and 147 m/s outward; its magnitude is
159 m/s, not the 69 m/s difference in speed magnitudes.

![Release and trajectories of the 40-minute example](images/216km_40min_encounter.png)

[SVG](images/216km_40min_encounter.svg) · [PNG](images/216km_40min_encounter.png)

Faster spin alone is not a rendezvous timing control. Holding angle and length
fixed, 25% faster counter-rotation gives a closest approach at +22.7 min but
misses by 187 km. Retargeting angle and spin together gives earlier 1 km passes
on the selected zero-reel branch, but loses mother altitude:

| Encounter | Counter-spin magnitude | Mother minimum altitude |
|---|---:|---:|
|25 min|1.731°/min|129.0 km|
|30 min|2.354°/min|155.8 km|
|35 min|2.728°/min|178.5 km|
|40 min|2.984°/min|199.4 km|

These examples use **less**, not more, counter-spin for earlier encounters.
They do not prove impossibility for other release epochs, lengths or reel rates.

## Adding active reel-in

Let the initial separation vector be ℓu, where u is a unit vector from collector
to mother. At release the relative velocity is

\[
\Delta\mathbf v=\dot\ell\,\mathbf u
 +\omega\ell\,(\mathbf{\hat z}\times\mathbf u).
\]

The two terms are independent. Spin gives velocity perpendicular to the tether;
reeling gives velocity along it. Inward reeling means ℓ̇ < 0. The reel speeds
below are **−ℓ̇: the rate at which the full separation shortens**. With one reel
at the mothership this is its take-up speed; with two reels it is the combined
shortening rate. This is a pre-existing velocity at release, not a release impulse.

The shooting calculation solves two initial mother velocity components to hit
the chosen offset closest pass, then resolves them into spin and reel rate.
We do not force counter-rotation on every candidate and quietly call a prograde
answer counter-rotating; both alternatives are identified explicitly.

**Keeping 216 km does not meet the altitude requirement on the sampled short-transfer
branch.** Searching release angles from −65° to +65° in 5° increments and refining
the largest minimum-altitude point gives 174.0 km for a 10-minute encounter and
189.2 km for a 15-minute encounter. Both include inward reel motion. This is a
bounded branch result, not a global proof over all Lambert branches or release epochs.

The following longer-tether examples pass the 200 km screen:

| Case | Catch after perigee | Initial length | Release angle¹ | Spin² | Reel-in speed | Capture speed | Mother minimum altitude | Power gap³ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Counter-rotating|10 min|450 km|+15°|−0.071°/min|**804 m/s**|**388 m/s**|203.34 km|15 min|
|Counter-rotating|15 min|300 km|+15°|−0.423°/min|**490 m/s**|**198 m/s**|205.97 km|20 min|
|More compact, prograde|10 min|320 km|+50°|+1.709°/min|**470 m/s**|**275 m/s**|202.28 km|15 min|
|More compact, prograde|15 min|260 km|+40°|+1.416°/min|**391 m/s**|**130 m/s**|206.81 km|20 min|

¹ Positive angle means the mother is ahead of the outward radial line. These
release attitudes differ from the earlier mother-behind counter-spin example.
² Inertial rotation; positive follows the orbital direction. The local orbital
angular rate at release is about +4.31°/min.
³ Time from release to geometric encounter. Electrical engagement takes additional
time and full-rated cable power is not established by proximity alone.

Collector encounter altitudes are approximately 224 km at +10 min and 379 km at
+15 min. With only 24 km between the first encounter and the mother altitude
floor, the 10-minute geometry has little vertical margin. These are targeted
examples, not an optimized set of mechanical designs or a finding that 804 m/s
is the minimum achievable 10-minute reel speed.

## What the reel and capture hardware would have to do

The selected counter-rotating cases require 48.2 or 29.4 km/min of pre-release
shortening. The faster encounter is purchased with a much more demanding reel
state, not a numerical trick that eliminates the large separation.

A 198 or 388 m/s close pass is not docking. A capture tether would have to engage,
pay out and limit loads. Relative kinetic energy is

\[
E_{\rm rel}=\tfrac12\frac{M_mM_s}{M_m+M_s}\,v_{\rm rel}^2.
\]

For two equal 500 t bodies at these same encounter speeds, that is about
4.90 GJ (15 min) or 18.83 GJ (10 min). These are mechanical energy scales, not
500 t re-integrated trajectories. Energy can remain in relative orbital/rotational
motion or be recovered; it need not all dissipate at engagement. [NASA's Comet
Hitchhiker concept](https://www.nasa.gov/wp-content/uploads/2016/03/niac_ono_comethitchhiker_phasei_finalreport_tagged.pdf)
examines finite payout for momentum and energy exchange, but does not validate
this particular orbital schedule or mechanism.

As a separate instantaneous screen, for a massless taut tether at locally constant
reel rate, tension divided by reduced mass is

\[
T/\mu_r=\ell\omega^2+\mathbf u\cdot(\mathbf g_m-\mathbf g_s).
\]

This is positive in all four examples. For equal 500 t bodies, the counter-rotating
10/15-minute cases imply roughly 269/186 kN tension and 216/91 MW of tension ×
reel-speed mechanical power at release. Reel acceleration would add another term;
these are not sized motors, cycle-average loads or complete prior reel histories.
Finite cable mass, elasticity, wave propagation, guide friction and winding limits
could materially change the result. Retracting the free cable after separation
also exchanges momentum with the mothership and has not been included.

After catching, unspooling changes spin. In the ideal constant-relative-angular-
momentum limit, spin scales as 1/ℓ²; gravity-gradient torque then couples spin to
orbital motion. A final tether length alone cannot independently guarantee both
the desired angle and spin at the next release. Atmospheric losses still require
external reboost; tether operations do not create net orbital energy.

## Spacecraft acceleration and controlled payout

The reel speed is not an acceleration, and it is not the transverse velocity to
insert into a centripetal-acceleration formula. For a taut massless line the more
general instantaneous relation is

\[
\frac{T}{\mu_r}=\ell\omega^2+\mathbf u\cdot(\mathbf g_m-\mathbf g_s)
                  -\ddot\ell,\qquad
a_s=\frac{T}{M_s},\quad a_m=\frac{T}{M_m}.
\]

Here \(\ddot\ell\) is the acceleration of the endpoint separation. Increasing
the inward reel speed requires extra tension; constant inward speed sets this
term to zero. Gravity-gradient effects dominate the constant-speed release loads
of the two counter-rotating examples. These are conditional endpoint loads, not
the peak loads of a solved preparation maneuver.

| Encounter | Reel-in speed at release | Each craft's tether acceleration, equal masses | Collector acceleration, mother ten times heavier |
|---|---:|---:|---:|
| +10 min | 804 m/s | 0.537 m/s² = **0.0548 g** | **0.0996 g** |
| +15 min | 490 m/s | 0.371 m/s² = **0.0378 g** | **0.0688 g** |

The local orbital gravitational acceleration is not a structural load on a
freely falling spacecraft. The accelerations tabulated here are the forces
transmitted through the tether attachment divided by spacecraft mass. An abrupt
commanded reel-speed change would introduce additional load. For example, an
inward separation acceleration of 1 m/s² adds 0.5 m/s² to each equal-mass body's
tether acceleration at otherwise unchanged instantaneous geometry.

Launching two connectors at about 100 m/s is consistent with sharing the
**relative-velocity-matching budget** of the 198 m/s encounter. It does not
cancel the spacecraft relative velocity: their subsequent momentum exchange is
through line tension. Finite miss distance, launch timing and connector steering
still need a solution. The 388 m/s encounter instead needs about 194 m/s per head
for equal sharing of that velocity difference. Launcher recoil depends on the
head and moving cable masses, not the full spacecraft mass; a head-only impulse
estimate is \(\Delta v_{craft}\simeq m_{head}u_{launch}/M_{craft}\).

### Payout with orbital gravity included

`loads.py` starts an ideal taut 1 km line at the saved closest encounter. Both
bodies have the current 2,435.9 t reference mass, and a controller holds constant
tension. It integrates central gravity and both bodies' response, stopping at
the first maximum separation, or when either body descends through 200 km. There
is no impulsive velocity matching at engagement. Cable mass, elastic waves,
engagement transients, thrust and subsequent recovery are excluded.

| Encounter speed | Acceleration on each craft | Time after connection to first maximum separation | Maximum separation |
|---|---:|---:|---:|
| 198 m/s (+15 min) | 0.01 g | 32.44 min | 135.75 km |
| 198 m/s (+15 min) | **0.03 g** | **5.50 min** | **33.26 km** |
| 198 m/s (+15 min) | 0.05 g | 3.40 min | 20.69 km |
| 388 m/s (+10 min) | **0.03 g** | **9.64 min** | **117.33 km** |
| 388 m/s (+10 min) | 0.05 g | 6.32 min | 75.33 km |

These lengths include the initial 1 km separation. Maximum separation means
zero radial payout speed, not zero relative velocity: about 11 and 10 m/s of
transverse motion remain in the two 0.03 g cases. A subsequent controlled
connected trajectory is still needed. Both stay above 200 km during this payout.
At only 0.01 g the 388 m/s case does **not** arrest separation before a body
returns below 200 km; the run ends there without treating the trajectory below
that limit as a feasible capture. Very gentle payout is not indefinitely benign.

For orientation only, straight-line braking with no gravity and equal masses
would give \(t\simeq v/(2a)\) and added separation
\(s\simeq v^2/(4a)\). The 198 m/s, 0.03 g case gives 5.61 min and 33.33 km by
that estimate. Its agreement is useful locally, but the 0.01 g result differs
substantially, demonstrating why long-duration payout needs orbital dynamics.

At 0.03 g, tension is **294 kN per 1,000 t of each craft**. With the current
equal 2,435.9 t proxies it is 717 kN; peak reel mechanical power is about 131 MW
for the 198 m/s encounter or 269 MW for the 388 m/s encounter. Extracted mechanical
work is about 23.1 or 83.4 GJ, respectively. This is work removed from orbital
motion by the ideal reel, not necessarily heat: a real mechanism could regenerate
some, store some or dissipate it. The v2 masses have not yet been sized.

A few hundredths of a g is appreciably below 1 g but is not microgravity. The
load must pass from the tether attachment into the entire craft, including tanks
and deployed structures. The corresponding force on 100 t of equipment at
0.03 g is 29.4 kN. This calculation establishes a structural design load scale;
it does not establish that the current slender craft or deployed arrays tolerate
it. Attachment alignment, load distribution, slew and smooth tension control
matter alongside peak acceleration. In particular, locking a short line at the
encounter would create a very different, much larger load; free controlled
payout is essential to the low-acceleration examples above.

The compact `loads_results.json` records energy removed and conservation checks.
Total orbital energy plus extracted reel work and total angular momentum are
audited. The 0.03 g, 15-minute case is also checked against smaller integration
steps and tighter tolerances. No complete trajectory arrays are stored.

## Numerical evidence and scope

`model.py` integrates planar central gravity with DOP853 and a prescribed collector
drag pulse. Mother minimum altitude is checked at endpoints and roots of radial
velocity, rather than accepting a coarse sample minimum. Shooting targets a miss
vector perpendicular to relative velocity, making the chosen epoch stationary
in separation. A separate bounded closest-distance search checks the encounter.

`results.json` retains release states, spin/reel decomposition, encounter states,
source hashes, failed 216 km altitude screens and tighter checks. Tight propagation
uses 5 s maximum steps for mother and 1 s for collector; both mother energy and
angular momentum are audited. The nominal shooting uses 60 s maximum mother steps;
the collector is independently integrated at 5 s. The endpoints are not refitted
during refinement. No full trajectory dumps or optimizer evaluation caches are
needed in source. The inherited thermal/compressor optimizer is never run here.

The current model excludes mother drag/thrust, connected attitude history,
tether mass and retraction recoil, capture mechanics and next-cycle closure.
Therefore the result is **a family of candidate encounter states**, not a claim
that those states can already be prepared and repeated with affordable hardware.

## Reproduction

From the repository root:

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.v2_reel_capture.run
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.v2_reel_capture.loads
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.v2_reel_capture.reference
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.v2_reel_capture.draw_reference
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.v2_reel_capture.draw
.venv/bin/python -m pytest -q tests/test_v2_reel_capture.py
```

The bounded result generation took about six seconds on the development machine;
this is an isolated orbital calculation, not a timing claim about the primary
constrained optimizer. The [v2 source handoff](../../docs/V2_TETHER_HANDOFF.md)
retains the older circular/resonant proposal; this investigation records the new
elliptical close-pass direction without declaring a numerical v2 release.

Validation on 2026-12-04, including the circular-station extension: **555 tests passed, one pre-existing publication-provenance
test failed**. Its frozen manifest references the already-deleted
`investigations/v1_layout/DRAWING_LENGTHS.md` and an earlier hash of
`docs/publication/V1_0_1.md`; both conditions were confirmed at HEAD, and neither
file was changed by this investigation. All eight cycle resolution/conservation
cases and the Kepler energy/angular-momentum audit passed. The publication
manifest was not silently rebaselined to obtain a green test suite.
