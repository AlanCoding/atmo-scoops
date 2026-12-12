# Fishing for atmospheric scoop divers

Conceptual v2 publication draft — two operating routes, not a frozen vehicle design or a new mass-payoff claim.

**Work paused, 10 December 2026.** Future work should begin with first-principles
analytical reasoning; the examples below are retained without further expansion.

## Start with a circular tethered pair

The starting picture is **two spacecraft on a connected circular-orbit system**:
a lower atmospheric collector, an upper mothership with large solar arrays and
propulsion, and a roughly radial tether maintaining tidal alignment. The lower
craft is the trawler's net. The upper craft supplies power and replaces orbital
momentum lost to collection. The two endpoints share an angular rate; they are
not independent circular satellites at their respective free-orbit speeds.

![Circular, tidally aligned trawler](../../investigations/circular_fishing/images/intro_trawler.png)

This is an ideal introductory geometry. Drag tilts and perturbs a real tether;
control is needed. Atmospheric tether control has an established literature,
including [NASA's atmospheric perturbation/control study](https://ntrs.nasa.gov/citations/19800053269).
It does not establish the feasibility of this particular gas-production system.

A short account of how the investigation developed:

1. **Continuous circular trawler:** separates collection from propulsion, but
   leaves a long tether connected through atmospheric exposure.
2. **Continuous elliptical pair:** concentrates collection near perigee, but
   variable orbital angular rate drives attitude dynamics. Exact passive radial
   alignment cannot simply be assumed throughout the ellipse; active control is
   not forbidden. The [NASA tether handbook](https://ntrs.nasa.gov/api/citations/19980018321/downloads/19980018321.pdf)
   discusses eccentric-orbit libration.
3. **Release through collection:** removes the requirement to keep the long line
   connected during the dive. An earlier study targeted a catch within 10–15
   minutes to restore power quickly. It found possible free-flight encounters,
   but that deadline imposed demanding release and reel states.
4. **Current direction:** distinguish a **paired elliptical system**, serviced
   after each collection pass, from a **circular station** serving multi-pass
   collectors. For the paired case, replace early power reconnection with
   exchanged batteries and thermal/product modules. Choose encounter time for
   retrieval and the next launch, rather than charging urgency.

The primary purpose of the tether is now **setting and recovering the collector's
orbit each cycle**, not maintaining a nearly permanent tidally locked formation.
The mothership supplies external propulsion; tether forces redistribute momentum
between the bodies but do not replace that external impulse.

## Publication figures

- **Earlier early-catch comparison 1 — release orientation:** [SVG](../../investigations/v2_reel_capture/images/260km_15min_release.svg) · [PNG](../../investigations/v2_reel_capture/images/260km_15min_release.png).
- **Earlier early-catch comparison 2 — dive trajectories:** [SVG](../../investigations/v2_reel_capture/images/260km_15min_dive.svg) · [PNG](../../investigations/v2_reel_capture/images/260km_15min_dive.png).
- **Earlier early-catch comparison 3 — close-pass connection:** [SVG](../../investigations/v2_reel_capture/images/260km_15min_catch.svg) · [PNG](../../investigations/v2_reel_capture/images/260km_15min_catch.png).
- **Earlier early-catch comparison 4 — controlled payout:** [SVG](../../investigations/v2_reel_capture/images/260km_15min_payout.svg) · [PNG](../../investigations/v2_reel_capture/images/260km_15min_payout.png).
- **Earlier early-catch comparison — acceleration versus drag and Kevlar mass:** [SVG](../../investigations/v2_reel_capture/images/reference_loads.svg) · [PNG](../../investigations/v2_reel_capture/images/reference_loads.png).
- **Background — self-propelled collector:** [SVG](../../investigations/circular_fishing/images/intro_self_propelled.svg) · [PNG](../../investigations/circular_fishing/images/intro_self_propelled.png).
- **Background — continuous trawler:** [SVG](../../investigations/circular_fishing/images/intro_trawler.svg) · [PNG](../../investigations/circular_fishing/images/intro_trawler.png).
- **Background — release and catch:** [SVG](../../investigations/circular_fishing/images/intro_release_catch.svg) · [PNG](../../investigations/circular_fishing/images/intro_release_catch.png).
- **Circular station 1 — orbit:** [SVG](../../investigations/circular_fishing/images/circular_orbit.svg) · [PNG](../../investigations/circular_fishing/images/circular_orbit.png).
- **Circular station 2 — capture and payout:** [SVG](../../investigations/circular_fishing/images/circular_capture.svg) · [PNG](../../investigations/circular_fishing/images/circular_capture.png).
- **Circular station 3 — four-collector launch sequence:** [SVG](../../investigations/circular_fishing/images/circular_fleet.svg) · [PNG](../../investigations/circular_fishing/images/circular_fleet.png).

## Paired elliptical system: exchange, separate, pull, collect, retrieve

The paired collector makes one pass before returning for service. The design
intent is **no collector deployment of solar arrays, radiators or cooling racks**.
It carries charged batteries and enough thermal storage for the sortie; the
mothership charges, cools and services exchanged hardware. Product can return as
stored gas for station processing, rather than requiring a complete onboard
coast liquefaction plant. This is an architectural direction, not a mass credit
already applied to a sized v2 vehicle.

The working sequence is:

1. Engage a tether after collection, preferably during the high coast where a
   slower encounter is available. Retrieval need not coincide exactly with apogee.
2. Bring the craft together under controlled tension. A close pass, a stopped
   payout and physical docking are three different events.
3. Exchange batteries, product tanks and thermal modules. Carry **10 minutes** as
   a provisional service-time input, not a demonstrated robotic exchange time.
4. Orient for departure and use a short telescoping pusher to create clearance
   and initial separation. Maintain a connection while paying out line.
5. Use the remaining outbound arc, gravity-gradient dynamics, mothership thrust
   and controlled line motion to prepare the release angle and velocity.
6. Apply the substantial pull through the reel, then release before atmospheric
   collection. The collector has no main thruster.
7. Collect on the lower-perigee path; return for another controlled engagement.

“Ammonia,” rather than ammonium, is the coolant. Exchanging cold ammonia alone
**does not instantly reset the hot metal fins**: heat still must conduct into
and transfer through that coolant. Options include exchanging complete thermal
cartridges, using onboard cold inventory without radiating during the sortie,
or cooling the retained metal through station services. The front SiC bank
needs its own reset/interface solution; a normal liquid-ammonia loop is not an
unqualified high-temperature cooling interface. Keeping spare charged/cold
modules means the station can regenerate them over longer than the docking
interval, but their mass and heat-rejection load belong in the system budget.

### Mechanisms and a worked preparation maneuver

Three separate mechanism illustrations keep the operations distinct:

- **Lasso / distant engagement:** [SVG](../../investigations/v2_reel_capture/images/paired_lasso.svg) · [PNG](../../investigations/v2_reel_capture/images/paired_lasso.png).
- **Telescoping pusher:** [SVG](../../investigations/v2_reel_capture/images/paired_pusher.svg) · [PNG](../../investigations/v2_reel_capture/images/paired_pusher.png).
- **Tether acceleration:** [SVG](../../investigations/v2_reel_capture/images/paired_reel.svg) · [PNG](../../investigations/v2_reel_capture/images/paired_reel.png).

These are hardware concepts, not three separately validated flight phases. In
particular the worked trajectory below ends in a finite-speed close pass, not the
zero-speed distant lasso geometry.

A forward calculation now starts with a **finite pusher stroke**, propagates both
craft through drift and a finite tension maneuver, releases them, includes
collector drag, and reaches a targeted return. **This example raises initial
center-of-mass apogee to 10,000 km**, rather than retaining the earlier 1,314 km
reference. Equal **1,000 t** point masses, a massless tether, and a ten-minute
pre-departure service allowance are explicit assumptions. No mothership thrust
is applied during this one calculated arc; restoration between cycles remains
necessary and unsolved.

![Actual calculated orbital paths](../../investigations/v2_reel_capture/images/paired_prepared_orbit.png)

[Orbital paths SVG](../../investigations/v2_reel_capture/images/paired_prepared_orbit.svg)

| Action | Time relative to collector perigee | Calculated motion |
|---|---:|---|
| Service completes; push begins | −91.0 min | Centers initially 1 km apart; service interface not modeled |
| Pusher finishes | −90.3 min | About 40 s over **2 km of effective stroke**, reaching **101 m/s relative separation speed** |
| Drift / light-load payout | −90.3 to −40.3 min | Separation grows from 3 to **255 km** |
| Tether loading begins | −40.3 min | **100 kN tension**, initially braking 52 m/s outward motion |
| Powered reel-in and release | −35.9 to −29.4 min | After outward motion stops at **262 km**, separation falls to **251 km**; release at **48 m/s inward line speed**, **115 m/s total relative speed** |
| Atmospheric collection | 0 min | Collector perigee **83.906 km**; mother orbit perigee **220 km** |
| Close-pass engagement target | +101.0 min | Near **9,974 km altitude**; **1 km** miss at **92 m/s** relative speed |

The radial force is applied equally and oppositely; the mother is not held fixed.
The pusher loads each craft at **0.129 g** and peaks near **128 MW mechanical
power**. The reel loads each at **0.0102 g**. It first extracts up to **5.21 MW**
while the line pays out, then supplies up to **4.82 MW** while shortening it.
The integrated tether-force impulse is about **66 m/s per craft in magnitude**;
that scalar impulse is not the vector change in relative velocity, because the
line rotates and orbital gravity acts throughout.

**Cable length is not powered stroke.** The line inventory reaches 262 km, but
this pull reels in only about **11 km from maximum extension**. The pusher's
2 km effective stroke is therefore about one fifth of that inward working
stroke, not two orders of magnitude shorter. This example establishes a real
trajectory; it does not yet establish the desired mechanical advantage or a
credible 2 km telescopic-boom design. A straight-line estimate would need roughly
13 km of pusher stroke to reduce its load to 0.02 g per craft at this same speed;
that change would require trajectory retargeting.

![Preparation distance, line speed and craft loads](../../investigations/v2_reel_capture/images/paired_preparation_history.png)

[Preparation history SVG](../../investigations/v2_reel_capture/images/paired_preparation_history.svg)

Starting tether loading only **ten minutes after the pusher** also produced a
return in a separate bounded shooting case. It required **159 m/s** from the same
2 km pusher stroke (**0.323 g per craft**), followed by about **58 minutes** of
weaker tension beginning at −80.5 minutes. The line was still **paying out at
78 m/s at release**; it is not the same inward-release sequence. This case does
not improve the pusher requirement and is not selected. Earlier loading is an
available control, not an automatic improvement.

The selected return still needs capture before docking. Applying the prior ideal
0.01 g-per-craft payout calculation at the 1 km encounter stops outward line
motion after another **8.13 minutes**, at **22.8 km separation**. It does not
complete retrieval or module exchange. The complete service-to-service cycle
has not been closed. In particular a cable cannot brake inward approach merely
by pulling harder; retrieval requires an appropriate orbital/control sequence.

The drag pulse is recomputed from the released orbit using the inherited inlet
and skin model, rather than copying the former low-apogee impulse. It supplies
approximately **4.13 MN·s** in this example. It remains a prescribed osculating-
orbit pulse: perturbation feedback, reacting intake physics, higher-speed cooling,
variable craft mass, tether inertia and retrieval recoil are outside this screen.
No collector throughput, thermal adequacy or new mass payoff is inferred.

[paired_maneuver.py](../../investigations/v2_reel_capture/paired_maneuver.py) and
[compact results](../../investigations/v2_reel_capture/paired_maneuver_results.json)
reproduce the trajectory. Tighter integration changes the return miss distance
by about **0.13 m** without retargeting. The orbital movement is calculated;
the short-pusher/long-reel hardware architecture is still an engineering question.

### Earlier late-encounter bearings at the lower apogee

A new small orbital calculation removes the early-catch deadline. It uses a
**1,000 t constant collector mass proxy**, the existing approximately **6.98 MN·s**
drag pulse, and the inherited **83.906 × 1,314.326 km** incoming collector orbit.
The lighter mass is the earlier collector-only screening choice, not a newly
sized no-deployment craft. Collection, drag feedback, tether inertia, mother
thrust and service are not integrated in this free-flight screen.

Release is at **−10 minutes** relative to reference perigee. The mother must have
an osculating perigee of at least **200 km**; that is a geometry screen, not a
claim of zero drag on deployed solar arrays. The calculation varies the two
mother encounter-velocity components, minimizes their difference from the
collector, and propagates backward to find the required release state. Some
cases also cap release separation. These are local endpoint searches, not the
primary spacecraft optimizer and not a complete tether-control solution.

| Encounter after perigee | Required separation at release | Relative speed at encounter | Inward reel speed at release | Transverse relative speed at release |
|---|---:|---:|---:|---:|
| 30 min | 333.6 km | 45.9 m/s | 266.5 m/s | 269.0 m/s |
| 40 min | 372.5 km | 35.7 m/s | 211.3 m/s | 329.6 m/s |
| 40 min, separation capped | 260.0 km | 82.4 m/s | 291.1 m/s | 103.2 m/s |
| Near apogee, 49.23 min | 438.7 km | **33.3 m/s** | 170.9 m/s | 408.8 m/s |
| Near apogee, separation capped | 260.0 km | **68.9 m/s** | 235.3 m/s | 148.7 m/s |

The last row's release line points **61.9° ahead of the outward radial direction**.
Its total relative release velocity is **278.3 m/s**: reel speed is only its
along-line component. An inward pull cannot independently prescribe the
transverse component; prior motion and tether orientation must supply it.
These are velocities required at release, not a calculated maneuver Δv from the
post-pusher state. That earlier state and the finite pull have not been solved.
The post-drag collector apogee is approximately **1,285.8 km**. These returns
are intentionally slower than the earlier catch, but minimum catch speed alone
favors longer and faster-moving release configurations.

The numerical encounter targets coincident point positions only to measure the
required velocity mismatch. They are **not collision or docking commands**:
physical tether engagement and payout must begin with clearance. A 69 m/s
encounter still needs braking before exchanging tanks. The attempted 150 km
release-cap searches did not produce accepted solutions; this is not a proof
that all trajectories or powered preparations at that length are impossible.

For timing scale only, equal bodies each accelerating at 0.02 g along an ideal
straight capture line would remove 69 m/s of relative speed in about **2.9 minutes**,
using about **6 km** of additional payout. This ignores orbital gradients and
subsequent retrieval. The ten-minute module exchange allowance begins after
retrieval/docking; it is not the total time between encounter and relaunch.

### Why zero speed at zero distance is not the free-flight target

Two bodies at the same position and velocity have the same osculating orbit.
After the drag pulse, central-gravity propagation is reversible and unique.
Different coasting perigees therefore cannot produce both identical position
and identical velocity at the later encounter without an intervening force.
A tether or mothership maneuver can perform that final matching.

At a common apogee radius, the speed for a chosen perigee radius is

\[
v_a=\sqrt{\frac{2\mu r_p}{r_a(r_a+r_p)}}.
\]

The 200 km mother perigee produces the approximately **33.3 m/s** apogee speed
excess above the post-drag collector in the simplest shared-apogee case. This
independent vis-viva calculation agrees with the two-variable numerical search.

Your **lasso at a distance** is a genuinely different target. An illustrative
mother can be **48.1 km radially above the collector**, at simultaneous apogees,
with **exactly the same inertial velocity** and a 200 km perigee. But it is only
instantaneous relative rest: differential gravity is about **0.084 m/s²**, so
it does not stay there without control. This example also demands **552 km**
separation and **585 m/s total relative velocity** at the −10-minute release.
It demonstrates the geometry, not a preferred low-cost cycle. A distant slow
engagement must be judged together with retrieval time and preparation cost.

### The small pusher is useful, but does not yet prepare these states

For the 260 km / near-apogee return, an illustrative service interval of ten
minutes on the mother's orbit leaves about **28.6 minutes** for passive drift
before the next −10-minute release. A local two-body sensitivity calculation,
choosing the best initial push direction for separation alone, gives:

| Initial relative push | Separation after that drift |
|---|---:|
| 1 m/s | 3.5 km |
| 5 m/s | 17.5 km |
| 10 m/s | 35.1 km |

The linear estimate for 260 km is about **74 m/s**, even before asking for the
correct final angle and velocity. This is a passive-drift screen with no tension
or station thrust, and does not allocate retrieval time. It is not a lower bound
on every controlled preparation. It does
show why a tiny pusher followed by passive drift cannot be assumed to generate
our selected free-flight release state. Longer controlled payout, powered
mothership phasing, different service/encounter phases, or a different return
family must be part of the next calculation.

A short pusher followed by long-stroke tether actuation remains a useful hardware
concept. A cable can pull but not push, and radial tension does not set all
relative-velocity components independently. Therefore we should not assert that
it is universally superior to every mass driver, or hold the initial separation
angle fixed through orbital drift. Both the pusher stroke and the tension history
must respect finite acceleration and power.

The remaining complete-cycle calculation should solve **from service departure to service return**,
with service time, pusher impulse, tension/payout history and mother thrust
explicit. Keep altitude and collector thermal endurance constraints, but allow
encounter time, encounter separation and residual velocity to trade together.
Reject any proposed tension history that requires a cable to push. Optimize the
full mechanical cycle before naming an apogee catch or any of the rows above as
its preferred design.

A useful starting window is **40–50 minutes after perigee**, rather than forcing
exact apogee. At the same 260 km release separation, the 40-minute example catches
at 82 m/s rather than 69 m/s, but offers roughly nine more minutes before the
next dive. That time may be more valuable for retrieval, swapping and preparation
than the lower catch speed. This is a recommendation for the next controlled
trajectory study, not a selected repeating orbit.

### What we retain from the early-catch attempt

The earlier **260 km / +15-minute** example had **391 m/s reel-in**, **130 m/s
encounter speed**, and a mother minimum altitude of **206.8 km**. Ideal controlled
payout at 0.02 g arrested outward separation after another 5.6 minutes. It showed
that release/recapture could avoid an instantaneous docking impulse, but did not
solve how to prepare or repeat the release. The assumed need to reconnect power
within minutes is now removed. Its diagrams and load/tether calculations remain
in the [numerical investigation](../../investigations/v2_reel_capture/README.md);
they are comparisons, not the current preferred operating sequence. They used
2,436 t per craft, so changes in capture speed are not a controlled mass-matched
comparison with the new 1,000 t collector screen.

[late_return.py](../../investigations/v2_reel_capture/late_return.py) and its
[compact results](../../investigations/v2_reel_capture/late_return_results.json)
reproduce the new table without the thermal/compressor optimizer. Forward checks
recover the target to below a millimetre; tighter collector integration shifts
its endpoint by about 2 cm. These numerical checks establish the endpoint
calculation's accuracy, not feasibility of the connected maneuver or thermal
turnaround.

## A circular station fishing for four collectors

This route releases each collector **directly from the station's own altitude**.
A retrograde launch impulse changes its circular velocity into an elliptical orbit
with an atmospheric perigee. A short pusher plus tether payout/pull is a proposed
way to supply that impulse; it is not assumed to come from a short rigid track. The collector then makes several unpowered collection
passes. Drag lowers its apogee. When it returns below the station, an extended
line catches it and pays out under controlled tension. Subsequent retrieval,
unloading and launch belong to the station. Collectors retain their folding
solar panels, radiators, batteries and processing equipment throughout.

![Circular-station and collector orbits](../../investigations/circular_fishing/images/circular_orbit.png)

Here **4:5 means four station revolutions while a collector makes five
atmospheric passages**. The ellipse gradually decays, so elapsed flight time
must be summed over the changing orbits. The calculation solves the station
altitude for simultaneous longitude and epoch alignment at the final collector
apogee. This convention is the inverse of some earlier investigation labels.

For comparison, retain the 83.906 km perigee and **2.865 m/s integrated drag per
pass** from the current collector reference. This is a prescribed-load orbital
screen, not a new collection/thermal optimization at the higher apogee. Collector
mass stays at **2,436 t**. Choose a **9,744 t station**, four collector masses,
as an explicit recoil assumption, separately from the decision to operate four
collectors. Total station plus four collectors is **19,487 t before tether
equipment**. The station's hardware mass has not been sized.

### What the resonances give

| Quantity | **4:5 reference** | **3:4 alternative** |
|---|---:|---:|
| Circular station altitude | **2,504 km** | **3,498 km** |
| Station orbital period | 138.84 min | 162.80 min |
| Collection passes per sortie | 5 | 4 |
| Collector sortie time | **9.26 h** | **8.14 h** |
| Retrograde release push | **551 m/s** | **703 m/s** |
| Station-to-collector distance at catch | **71 km** | **66 km** |
| Body-to-body relative speed at catch | **512 m/s** | **672 m/s** |
| Mismatch to a radial, corotating tether tip | **458 m/s** | **630 m/s** |

These are **alignment solutions, not passive zero-speed catches**. A radial
tether tip moves more slowly than the station, but still too fast for the
returning collector. The connector's trajectory and velocity must accommodate
that difference. The line cannot simply be latched rigidly with the mismatch
ignored. The 1 km closest-pass mechanism of the sister-ship example is not copied
onto this tens-of-kilometres radial reach.

![Controlled payout after capture](../../investigations/circular_fishing/images/circular_capture.png)

For a simple controlled-payout screen, connect an ideal massless line at that
alignment, then let both craft respond freely to gravity and constant tension.
The mother is **not artificially held circular during this capture calculation**.
A **0.05 g collector load** gives **0.0125 g on the four-times-heavier station**:

| Quantity during payout | **4:5 reference** | **3:4 alternative** |
|---|---:|---:|
| Tension | 1.194 MN | 1.194 MN |
| Time to first maximum separation | **15.00 min** | **18.47 min** |
| Maximum line length | **252 km** | **392 km** |
| Relative speed remaining there | 43 m/s | 19 m/s |
| Peak mechanical extraction power | 398 MW | 608 MW |
| Mechanical work extracted | 216 GJ | 390 GJ |
| Kevlar fiber, 0.75 GPa allowable | **579 t** | **899 t** |
| Fiber mass / station + four collectors | **3.0%** | **4.6%** |

The 4:5 fiber is about **24% of one collector** or **6% of the assumed station**.
Its solid-fiber-equivalent diameter is **45 mm**, before rope packing, jacket or
power conductors. This is one reusable capture line for sequential catches,
not one line for each collector. It is sized to maximum payout, not just the
71 km initial reach. Moving from 0.75 to 0.5 GPa allowable raises its fiber mass
to about **868 t**. The same material and omitted-hardware qualifications as the
sister-ship estimate apply, and distributed cable mass remains absent from the
capture dynamics.

The 0.05 g load is about **37 times the reference collector's peak atmospheric
drag acceleration**. Gentler capture is not automatically better: the 0.02 and
0.03 g screens did not reach a payout maximum within their 100-minute horizon
or before a craft crossed the 200 km floor. At 0.1 g, the 4:5 payout is shorter
(150 km) but the stronger uniform cable rises to about 690 t and retains more
transverse speed. The 0.05 g example is a useful first reference, not an optimum.
Changing the mother mass to one or ten collector masses changes the 4:5,
0.05 g fiber estimate to approximately **405 or 644 t**, respectively.

Stopping separation is not retrieval. The station must then guide the coupled
motion, reel the collector in, transfer product and recover its desired orbit.
Those operations, their peak loads, and the complete recurring fleet schedule
remain unsolved. This is why there is no v2 mass-payoff number here.

### Does aerodynamic L/D = 1 make 3:4 possible at the lower station?

Here L/D is **aerodynamic lift-to-drag ratio**, not spacecraft
length/diameter. Apply lift inward, with total lift impulse equal to drag impulse,
and allow it to rotate the collector's orbital apsides. Lift changes direction
without receiving a fictitious propulsive energy credit.

At the inherited low drag acceleration, its influence on resonance is small:

| Solved family | No lift | Inward L/D = 1 |
|---|---:|---:|
| 4:5 station altitude | 2,503.70 km | 2,500.73 km |
| 3:4 station altitude | 3,498.02 km | 3,494.49 km |

Keeping the **2,504 km station** and trying to catch after just four passages
leaves about **72.8° of phase error without lift**, versus **72.6° with L/D = 1**.
The resulting separation is about **10,500 km**. Outward lift of the same magnitude
does not rescue it either. Thus 3:4 is available by moving the station higher;
L/D = 1 does **not** buy that shorter sortie at the 4:5 station under these loads.
This does not rule out lift with much greater atmospheric impulse or a different
collector mass, perigee and harvesting design.

The force scale explains the small effect. The initial 4:5 ellipse has about
**1.51 m/s² of outward radial acceleration at perigee**, from
\(v_p^2/r_p-\mu/r_p^2\). At L/D = 1 the inherited peak inward lift acceleration
is only **0.0133 m/s²**, less than 1% of that value. It cannot make this heavy
reference collector linger near constant altitude merely by adding unit L/D.

An independent finite-duration replay of the saved drag pulse, with lift normal
to velocity, shifts the required station altitudes by only **42–58 m** relative
to the impulse model. The comparison survives that refinement. Its force history
is still prescribed: it does not close density feedback, winds, J2, atmospheric
uncertainty, changing gas inventory or a new cooling/collection cycle.

### Four collectors and the price of the launch

![Four-collector first-sortie sequence](../../investigations/circular_fishing/images/circular_fleet.png)

Four evenly phased collectors provide an upper-bound return interval of
**9.26 h / 4 = 2.31 h** for the 4:5 case, before servicing time. With an illustrative
one-hour total catch/retrieval/unloading/relaunch allowance per collector, the
average interval becomes **2.56 h**. The 3:4 equivalents are **2.03 h** and
**2.28 h**. The figure shows only the first sorties, staggered by one station
orbit; it does not hide that nonzero service time changes the eventual schedule.
Five dives' worth of product must fit in each collector. Retaining solar and
radiators is part of the architecture; five-cycle thermal and storage capacity
have not been established by this orbital calculation.

The direct release is a substantial mechanical operation. A 551 m/s launch
performed over a 540 m acceleration stroke implies about **29 g**. Limiting
acceleration to **0.1 g** instead requires about **155 km of acceleration distance**;
the 703 m/s alternative requires about **252 km**. Those are constant-acceleration
distance estimates, not designed launch tracks. A finite launch must be included
in the trajectory before claiming that the station can accomplish the assumed
point-release state.

The launch also transfers momentum to the station. For the assumed 4:1 station/
collector mass ratio, an uncompensated 4:5 launch gives the station approximately
**138 m/s of forward recoil**; 3:4 gives **176 m/s**. The circular pre-capture
station path therefore presumes accounted reaction management. An arriving
collector could help exchange that momentum with an outgoing one, and four
collectors make overlapping operations worth investigating, but no cancellation
is claimed without a coupled schedule. Station propulsion and the tether system
must ultimately restore the energy and angular momentum lost to atmosphere.

## Refinement: remove collector propulsion before judging the orbit

The first orbital screen above deliberately reused the complete v1.0.2 inertial
mass. That overstates the mass of a propulsion-free collector. The following
refinement replaces that assumption without claiming a newly closed v2 vehicle.
The earlier figures remain the original heavy-reference illustrations; the
260 km / 15-minute sister-ship trajectory also needs retargeting before using
these lighter masses.

### What the v1 mass actually buys

Allocating the current **2,435.9 t** v1.0.2 dry mass by subsystem use gives:

| Allocation | Dry mass | Share |
|---|---:|---:|
| Propulsion and its share of power, heat rejection, reserve hardware and margin | **1,588.4 t** | **65.2%** |
| Collection, compression, cooling, product processing, full hull and remaining support | **847.5 t** | **34.8%** |

This is more than deleting the **181.4 t thrusters**. Propulsion receives 93.3%
of the solar mass, 97.3% of the batteries, 86.6% of the electrical bus and 70.8%
of the shared heat buffer/radiator mass under this accounting. Solar and thermal
shares follow integrated energy; batteries follow their delivered-energy share;
bus allocation follows installed thrust power. These are attribution rules, not
proof that independently resized equipment scales exactly that way. The complete
component allocation is in [mass_split.json](../../investigations/circular_fishing/mass_split.json).

### Check the solar and battery allocation explicitly

The shared power systems **are split between their users**. The fractions below
are for the current **v1.0.2** saved cycle, not the earlier v1.0.1 hardware.
Masses exclude the separately allocated system margin.

| Shared component | Total mass | Propulsion allocation | Collection allocation | Propulsion share |
|---|---:|---:|---:|---:|
| Solar arrays | 482.2 t | **449.8 t** | 32.4 t | **93.3%** |
| Batteries | 377.3 t | **367.3 t** | 10.0 t | **97.3%** |
| Electrical distribution / conversion | 104.7 t | **90.7 t** | 14.0 t | **86.6%** |

Together, **95.1% of the solar-plus-battery mass belongs to propulsion**.
The full dry-mass ratio remains 65.2% propulsion / 34.8% collection because
substantial hardware remains outside the power system: the dive compressors
alone are **355.3 t**, or **14.6% of the entire craft**.

The saved cycle delivers approximately **31.116 MWh to thrust** and **2.418 MWh
to everything else**. Thus propulsion is **92.8% of delivered electricity**.
Including its allocated battery losses, propulsion accounts for **34.455 MWh**
of the **36.936 MWh** of used solar energy. This is the source of the solar split.
Available-but-curtailed sunlight is not treated as useful energy. The saved
cycle ends 0.028 MWh lower in battery inventory; crediting that small initial
energy contribution proportionally would change the solar attribution from
93.28% to 93.21%, leaving the quoted 65.2% whole-craft split unchanged. This
endpoint sensitivity is recorded in the audit rather than hidden as exact closure.

For batteries, allocation follows power while the battery is actually discharging:
`discharge = max(load − available_solar, 0)`, apportioned at each time by
`thrust_power / total_load`. Integrating gives **30.925 MWh of propulsion output**
from **31.770 MWh of total battery output**, hence the 97.3% share. The shared
battery's installed mass is energy-limited: **377.3 t from its 56.60 MWh rating**,
versus only **69.8 t from its 104.68 MW power rating**. Thus a hidden power-rating
minimum is not defeating this energy-based allocation. The collection share's
peak battery demand is about **3.69 MW**, also within its attributed mass's
power capability under the existing assumptions.

These figures explain the apparently conflicting ratios: **roughly 90/10 is a
good description of electricity use, but not total spacecraft mass**. Allocation
retains proportional installed headroom; it is not a claim that two separately
optimized systems would have exactly these masses or deployment histories.
The full time-history extraction and compact audit are reproducible with
[mass_split.py](../../investigations/circular_fishing/mass_split.py).

### A provisional mass for the self-servicing circular-route collector

The collector keeps all dive compressors, cooling banks/loops and the entire
540 m hull. The old reserve shell is assigned to propulsion; a collector that
repurposes that shell for product storage would retain some of it. Margin follows
the allocated hardware proportionally.

Removing propulsion also leaves about **426 kg/pass** available as product that
v1 consumed. Alongside its **402 kg/pass** liquid production, that roughly doubles
the product-side processing requirement. A simple proportional enlargement of
coast/product machinery adds **46.8 t including margin**, taking the collection
allocation to **894 t**. Retaining all shared thermal hardware instead gives
about **1,080 t** with that same machinery allowance. Neither calculation fully
resizes electrical power, thermal peaks, structure or five-pass product storage.

For orbital sensitivity, use **1,000 t**, with **900–1,200 t** as a provisional
range. Keep the station at **9,744 t** rather than shrinking it automatically with
the collector. This is a mass hypothesis for orbital mechanics, not a frozen
collector design or a new payoff result.

### More drag response and more lift authority

Hold the original geometry, perigee and **6.979 MN·s drag impulse per pass** fixed.
Retarget the circular station altitude for five dives and four station turns:

| Quantity | Original full v1 mass | Speculative collector |
|---|---:|---:|
| Collector dry/inertial mass | 2,436 t | **1,000 t** |
| Drag velocity loss per pass | 2.87 m/s | **6.98 m/s** |
| Circular station altitude | 2,504 km | **2,435 km** |
| Collector apogee loss after five passes / initial catch reach | 71 km | **170 km** |
| Body-to-body encounter speed | 512 m/s | **444 m/s** |
| Velocity mismatch to a passive radial tether tip | 458 m/s | **314 m/s** |
| Sortie duration before service | 9.26 h | **9.15 h** |
| Peak acceleration with lift equal to drag | 0.00136 g | **0.00331 g** |

Across 900–1,200 t, the five-pass apogee drop ranges from **188 to 142 km**.
The corrected mass makes atmospheric control substantially stronger, but it does
not eliminate the actively controlled catch. At the 1,000 t mass, L/D = 1 moves
the 4:5 station altitude by **7.3 km**. Attempting four passes at that same station
still leaves **73.3°** phase error, versus **73.9°** without lift. A separate 3:4
solution exists near **3,427 km**, or **3,418 km** with unit inward lift.

At 0.05 g collector tension, the unchanged capture controller and fixed station
mass give **21.3 minutes of payout**, ending at **317 km** separation. The uniform
Kevlar strength member is **299 t** at the same 0.75 GPa allowable. This capture
example permits station recoil during payout, with subsequent restoration by
station propulsion. It does not require the station to thrust continuously to
hold a perfect circle during capture. Cable inertia and engagement dynamics
remain absent; at this mass fraction that is a substantial qualification.

### Launch with a spool instead of a rigid track

The station supplies propulsion. Uncompensated launch recoil is a reaction budget,
not a requirement that the two-craft system conserve momentum in isolation.
In the finite-launch calculations below, station thrust explicitly holds its
circular trajectory against the tether reaction. Its propulsion hardware and
energy are not yet sized.

There is a direction issue with staging **higher and behind**: the initial tether
pull points toward the station, **forward** along the collector's orbit. It first
adds tangential speed. A successful deorbit release needs a later swing-through.
Staging **lower and ahead** initially gives the desired backward pull.

The numerical examples start at the station with a small mechanical push onto a
transfer ellipse. After half of that ellipse, its opposite apsis lies 100 or
200 km above/below the station's altitude. This needs no collector thruster and
no second circularization burn, but deployment of an unloaded line and engagement
are not modeled. Tension then gives constant collector acceleration until its
osculating perigee reaches **83.906 km**. Both payout and reeling are permitted;
these are not constant reel-speed commands. A 5 km station-clearance guard and
600 km line-length ceiling terminate unsuccessful cases.

| Staging position | Initial small push | Staging time | Pull acceleration | Pull time | Total preparation + pull | Maximum line |
|---|---:|---:|---:|---:|---:|---:|
| 100 km higher / behind | +18.9 m/s | 69.2 min | 0.10 g | 67.9 min | **137.1 min** | 320 km |
| **100 km lower / ahead** | **−19.2 m/s** | **68.0 min** | **0.10 g** | **9.9 min** | **77.9 min** | **262 km** |
| 200 km lower / ahead | −38.7 m/s | 67.5 min | 0.05 g | 19.7 min | **87.1 min** | 570 km |

The higher/behind example swings within only **5.05 km** of the station and needs
reel rates up to **665 m/s**. It is an existence example with poor clearance,
not a recommended trajectory. At 0.05 g that same staging case instead reaches
the 600 km line ceiling without producing the required perigee.

The 100 km lower/ahead example is the better starting point: maximum reel-in
rate **372 m/s**, maximum payout rate **124 m/s**, and no close station flyby.
Its 0.1 g load requires **0.981 MN tension** for the 1,000 t collector; station
propulsion must counter that vector force during this controlled-circle launch.
That is about **0.0103 g** on the assumed station. The 200 km lower/ahead option
halves the force but uses a longer line.

The 78–87 minute total is approximately **14–16%** of the 9.15-hour ballistic
sortie, compared with 25% for the upper staging example. Only 10–20 minutes is
the main powered pull; the half-orbit staging dominates elapsed time. Parallel
preparation may reduce the fleet bottleneck, but it requires explicit staging
and tether scheduling. These times exclude catch, retrieval and unloading.

For comparison, an ideally aligned 539 m/s throw requires **9.2 minutes and
148 km** at 0.1 g, or **18.3 minutes and 296 km** at 0.05 g. Those are kinematic
scales, not additional simulated trajectories. Hundreds of kilometres of launch
extent are an accepted architectural choice here.

Launch can set the tether strength more strongly than capture. A uniform line
sized for both the 100 km lower/ahead launch at 0.1 g and the 317 km capture payout
requires about **597 t of Kevlar strength member**. The 200 km lower/ahead option
at 0.05 g requires about **536 t**. These estimates use the maximum tension and
maximum deployed length across both operations, excluding drums, conductors,
protective layers and cable self-load. A longer, lighter-load launcher is a real
trade, not automatically a lighter tether system.

**Integration limit:** these finite launches reach the desired perigee, but do
not reproduce the point-release state used for the resonant return calculation.
Their release apogees are about 2,354 km and 2,226 km for the two lower staging
cases. Station altitude, staging phase and capture epoch must be solved together
before combining these launch and capture numbers into a repeating fleet cycle.
The calculations establish a useful timing and load scale without pretending
that this final closure has already been done.

## What this draft establishes

The **paired** route now prioritizes serviced, exchanged modules and no collector
deployment. Late encounters reduce the required matching speed, but do not solve
the substantial pre-release geometry and velocity preparation. The **circular**
route retains autonomous power and thermal deployment through a multi-pass
sortie, with resonant encounters and a larger launch/retrieval operation. Both
use external mothership propulsion. Neither yet establishes a periodically
closed hardware, thermal and orbital cycle or a new system payoff.

The numerical sources are the [paired investigation](../../investigations/v2_reel_capture/README.md)
and [circular-fishing calculation](../../investigations/circular_fishing/README.md).
The [source handoff](../V2_TETHER_HANDOFF.md) preserves the older continuously
radial resonant concept; its requirements are superseded where the current
paired/circular directions above differ.
