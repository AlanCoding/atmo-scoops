# Compressed product, shared propellant storage and compressor sizing

The accepted [v1.0.3 architecture](../../docs/V1_0_3.md) now selects shared
high-pressure storage for five **days**, a constant-radius receiver, and
low-pressure aft side tanks. See [the reproducible inventory/layout calculation](shared_layout.py)
and [its compact results](shared_layout.json). This supersedes the earlier
stepped-receiver packaging direction. It is not a new coupled payoff.
Pressure and capsule dimensions remain provisional: the
[pressure–volume study](../../docs/V1_0_3.md#pressurevolume-trade-before-freezing-storage)
compares 10–300 bar at fixed five-day output, including a denser 30-rail layout.
Its [calculation](pressure_trade.py) and [compact output](pressure_trade.json)
separate shell mass from packing limits and arbitrary rating rounding.

The studies below retain their original assumptions. They contain an initial
fixed-upstream comparison, compressor resizing, and a subsequent **coupled
reserve-conversion test**. These are distinct comparisons, not additive savings.

The initial reserve calculation below assumed twice the coast machinery and
retained the entire former low-pressure reserve barrel. The coupled test removes
those restrictions: the compact sphere returns axial space to the main receiver,
and actual mass flow through the coast compressors determines their capacity.
The initial **420.49-day** reserve estimate must therefore not be read as a
conclusion about an optimized high-pressure reserve architecture.

## Coupled reserve conversion

<!-- COUPLED_RESULTS_START -->

| Tighter-validated local candidate | Valve reserve | High-pressure reserve |
|---|---:|---:|
| Operating-orbit liquid payoff (days) | 381.04 | 381.50 |
| Dry mass (t) | 2,233.57 | 2,232.32 |
| Collection compressors (t) | 206.01 | 205.06 |
| Coast compressors (t) | 15.04 | 15.10 |
| Reserve booster (t) | 0.000 | 0.349 |
| All compressor hardware (t) | 221.05 | 220.50 |
| New liquid per orbit (kg) | 401.995 | 401.290 |
| Main receiver (m³) | 8,853.0 | 17,981.8 |
| Thruster reserve (m³) | 13,211.9 | 37.1 |

Both SLSQP searches terminated successfully, with a 0.05-day payoff accuracy setting: 2 iterations in the final feasible-start valve solve and 4 in the gas-reserve solve. These are local continuous solutions within the stated integer hardware branch, not global mixed-integer optima.

Admission is 99.9793% / 99.9706% (valve / high pressure). After later leakage and venting, retained incident mass is 99.9547% / 99.8601%. The existing capture constraint measures admission; it must not be described as a 99.9% total-retention guarantee. Later losses are 0.204 / 0.915 kg per orbit and are included in the product and payoff figures.

The high-pressure reserve ranges from 2.06 to 15.09 bar and refills from 11.1 to 27.2 minutes after perigee. Its axial bay is 4.37 m long, replacing the 233.32 m valve-reserve compartment.

![Coupled pressure and processing histories](coupled_histories.svg)

The compact [coupled comparison](coupled_comparison.json) includes exact selected-cycle inputs, optimizer seeds, bounds, termination records, mass budgets, closure residuals and conservation audits.

At this fixed mission point and integer hardware branch, compact storage saves 0.55 t of compressor hardware and 1.25 t of dry mass, while producing 0.705 kg less liquid per orbit. Payoff is 0.46 days longer. This is a near tie within model uncertainty, not a clear storage win or a general rejection of the architecture. Most of the improvement from the earlier 395.34-day compressor candidate is available with either reserve.

<!-- COUPLED_RESULTS_END -->

### Analytical payoff evidence: what the reserve conversion buys

The saved comparison supports a **small dry-mass benefit**, not a demonstrated
net payoff improvement. No new integration or optimization is needed to separate
these effects. At fixed orbital period \(\tau\), dry mass \(M\), and new useful
liquid per orbit \(y\),

\[
t_{payoff}=\frac{M\tau}{y},\qquad
\frac{t_{HP}}{t_{valve}}=
\frac{M_{HP}}{M_{valve}}\frac{y_{valve}}{y_{HP}}.
\]

The following mass differences come directly from the two saved complete budgets.
Negative values favor the high-pressure reserve. The reserve-system row includes
its booster, so it must not be added again as a separate compressor charge.

| Change from valve reserve to high-pressure reserve | Dry-mass change |
|---|---:|
| Collection compressors | −0.959 t |
| Coast compressors | +0.060 t |
| Low-pressure vessel structures | −5.842 t |
| Reserve system, including high-pressure vessel and booster | +3.162 t |
| Solar arrays | +2.047 t |
| Warm radiator | +0.766 t |
| Fixed cooling hardware and inventory combined | −0.233 t |
| External exchangers | +0.00035 t |
| Margin | −0.250 t |
| **Total** | **−1.248 t** |

All other mass categories are unchanged. Compression shaft energy rises by
**502.3 MJ/orbit** and plant energy by **38.0 MJ/orbit**: the compact reserve is
not an energy saving in this selected comparison. The physical opportunity is
to exchange a long low-pressure reserve compartment for compact storage, return
space to the main receiver, and reduce collection compression requirements.
Here receiver volume approximately doubles, but its inventory at peak pressure
also increases from 461 to 822 kg. Peak pressure therefore falls only from
4.931 to 4.417 kPa, rather than halving. A large first-bank mass reduction does
not follow automatically from the freed volume.

At the valve design's unchanged yield of **401.995 kg/orbit**, the HP design's
lower dry mass would give **380.829 days**, versus **381.042 days**: a saving of
**0.213 day (5.1 hours)**. This is a mass-only counterfactual, not a new feasible
cycle. The actual HP yield is **401.290 kg/orbit**, giving **381.498 days**.
Its mass falls 0.056%, while its yield falls 0.175%; the latter wins.

The exact break-even yield at the saved HP dry mass is

\[
y_{HP,break}=y_{valve}\frac{M_{HP}}{M_{valve}}
=401.771\ {\rm kg/orbit}.
\]

Recovering **0.480 kg/orbit** of additional useful liquid would therefore bring
this candidate to break-even, *if it adds no dry mass*. That is 67.5% of the
**0.711 kg/orbit** extra later leakage/venting in the HP cycle. Recovering all of
that extra loss at no added cost would give **380.823 days**. This is an explicit
conditional threshold, not evidence that the gas can actually be recovered for
free. Under that full-recovery assumption, only **1.284 t of additional dry mass**
could be added before losing the payoff advantage. Capsule shells, supports and
receiver transitions must be charged against that small allowance.

Reproduce this arithmetic in under a second, without loading trajectories:

```bash
.venv/bin/python -m investigations.storage_v1_0_3.reduced_payoff
```

The script checks the published payoff identities and summed dry masses, and
writes [reduced_payoff.json](reduced_payoff.json). Its inputs are the saved
budgets, so this is independent algebra on model outputs, not an independent
validation of the component mass laws.

**Product storage is a separate comparison.** The earlier conversion of liquid
product to 70-bar gas gave a conditional **415.400 → 412.519 days**, saving
16.894 t in a fixed-upstream subsystem budget. That is promising evidence for
*gaseous* product storage, not proof that retaining liquid product is optimal.
Nor is it a fully coupled storage result: gaseous product also changes the
delivered product specification. Its 2.881-day saving cannot simply be subtracted
from this differently sized 381-day design. Both current coupled candidates
retain liquid product.

### Packaging disposition

The stepped-receiver proposal is superseded by the accepted
[v1.0.3 layout](../../docs/V1_0_3.md#blender-handoff): a constant-radius central
receiver, separate aft side tanks at receiver pressure, and forward capsules
sharing product and propellant duties. The five-day bank is much larger than
the 37.1 m³ reserve-only numerical comparison. The new capsule wall calculation
uses a cylindrical shell relation, not the earlier sphere mass formula.

## Reference and metric

The frozen reference is 9 m in diameter and 540 m long, with an
83.906 km perigee, 1,314.326 km apogee and 98.7545-minute period. It produces
402.150 kg of new liquid and consumes 425.713 kg of propellant per orbit.
Its 2,435.907-tonne dry mass gives **415.400 days** of operating-orbit mass
payoff. The accepted reserve already stores gas at low pressure, supplied through
a valve from the main receiver; it does not liquefy thruster propellant.

For this comparison,

\[
 t_{payoff}=\frac{M_{dry}}{m_{new\ product\ per\ orbit}}
             \frac{T_{orbit}}{86400}.
\]

Gas cases count new mixed compressed air instead of separated cryogenic liquid.
Initial gas charge, the protected residual inventory and recycled propellant
are excluded from new product. Gas and liquid are different delivered products;
this is a mass comparison, not an equal-service or market-value comparison.
As in the current reference, export to circular apogee and the return mission
are outside this operating-orbit metric.

## Initial fixed-upstream storage comparison

Each case stores five orbits of product, about 2,011 kg, before a finite
last-coast handoff. Propulsion consumes its scheduled 426 kg each orbit. This means five-pass
product accumulation plus one scheduled burn inventory, not five additional
emergency burns. A
minimum 1 bar is imposed during withdrawals, including product handoff.
The table uses the selected pressure sample, followed by modest hardware
margins and an independent tighter five-pass recurrence calculation.

| Change from v1.0.2 | Nominal pressure | Internal tank volume | New storage, booster and heat-transfer mass | Conditional spacecraft payoff | Change |
|---|---:|---:|---:|---:|---:|
| Product becomes compressed gas; original reserve retained | 70 bar | 32.0 m³ | 17.53 t | **412.52 days** | −2.88 days |
| Thruster reserve becomes high-pressure gas; product stays liquid | 10 bar | 50.1 m³ | 4.05 t | **420.49 days** | +5.09 days |
| Product and propellant share a gas bank | 20 bar | 138.1 m³ | 19.71 t | **416.99 days** | +1.59 days |

![Pressure trade](storage_pressure.svg)

The pressure curves are shallow. They show a broad compromise between residual
inventory/volume at low pressure and vessel/compression costs at high pressure,
not compelling exact choices of 70, 10 or 20 bar.

| Mass change before the existing 25% margin | Product only | Reserve only | Shared |
|---|---:|---:|---:|
| New high-pressure storage and booster | +17.53 t | +4.05 t | +19.71 t |
| Additional low-pressure coast compressor capacity | — | +17.63 t | +17.63 t |
| Solar array | −12.45 t | +2.66 t | −9.94 t |
| Refrigerator | −17.44 t | — | −17.44 t |
| Liquid tanks, separator, allocated product exchanger | −1.15 t | — | −1.15 t |
| Replaced reserve valve/feed allowance | — | −1.35 t | −1.35 t |
| Added radiator | — | +0.89 t | — |
| **Net dry-mass change including margin** | **−16.89 t** | **+29.86 t** | **+9.32 t** |

The product case mostly gains through electricity savings: removing the
refrigerator is almost cancelled by pressure-vessel mass. Net electrical
changes are −3,094 MJ/orbit for product-only, +663 MJ for reserve-only and
−2,468 MJ for shared storage. Battery mass is retained.

The reserve penalty is upstream of the small high-pressure booster. Gas formerly
burned directly from the low-pressure receiver must now be retained and pumped
through the coast train. Its extra 426 kg is slightly greater than the existing
402 kg product flow, approximately doubling coast throughput. The initial uniform-scaling assumption assigns
17.63 t of additional low-pressure compressor mass. The coupled investigation
above replaces that assumption with a live capacity calculation. Actual high-pressure booster
masses, including their intercooling allowance, are only 0.27, 0.15 and 0.39 t
for the three cases.

**The old 31.77 t low-pressure reserve barrel is retained as collection buffer.**
Deleting it outright would remove space needed for gas that no longer goes
straight to the thrusters during the dive. This is deliberately a fixed-buffer
comparison, not an optimal repartition of the hull. A volume screen retains
space for the complete new batch at 500 K and the existing receiver pressure
rating; that necessary bound does not establish live capture or cooling.
A redesigned, smaller buffer might save some barrel mass. Saving **7.45 t before
margin** elsewhere would erase the shared case's present disadvantage, so the
1.59-day difference is not a robust rejection of the shared architecture.
Reserve-only needs 23.89 t of additional savings to break even.

### Geometry and material assumptions

Pressure vessels use real internal gas density and the exact spherical Lamé
stress relation, with 150 MPa allowable stress, 2,700 kg/m³ shell density,
1.5 proof factor, 1.5 shell/support mass multiplier, a 1 mm wall floor and a
10% pressure-rating margin. These are conditional aluminum construction
assumptions, not qualified pressure-cycle or oxygen-service hardware.

Product-only preserves the current layout and uses small spheres in the spare
annular package region: 352 spheres about 0.58 m in diameter, occupying a
79.4 m³ conservative package envelope. This count is a consequence of the fixed
layout, not a recommendation to manufacture hundreds of tanks. Full-bore
repacking is a separate geometry choice. Reserve-only uses one 4.60 m sphere
and the shared case one 6.48 m sphere, with package envelopes of 101.3 and
279.2 m³ respectively. Tank heat exchangers, booster, fittings and service
allowance are included; the low-pressure buffer is not silently exchanged for
these volumes without a capacity check.

At unchanged density, increasing the shared vessel's allowable stress from
150 to about 249 MPa would erase its present mass disadvantage. This is a
specific-strength sensitivity, not credit for an unqualified composite tank.
Manufacturing, oxygen compatibility, fatigue and support loads could move the
answer in either direction. A pressure-vessel family change therefore deserves
its own comparison rather than a precise architectural conclusion from 1.6 days.

### Finite tank and electrical calculations

The tank integrates mass and internal energy with real HEOS N₂/O₂/Ar properties,
inlet and withdrawal enthalpy, and finite conductance to the prescribed warm
loop. Boosters use isentropic real-gas endpoints with the existing finite
compressor efficiency, intermediate cooling and at most 3:1 nominal pressure
ratio per block. They are conservatively sized for the fixed nominal delivery
pressure, even when the tank is emptier. This is not an ideal isothermal pump.

The constrained subproblem varies log volume, log heat-transfer conductance,
log protected residual mass and starting gas temperature. It minimizes storage
hardware mass subject to peak pressure, feed pressure, 200–500 K gas bounds,
packing and five-pass temperature recurrence. Pressure is an outer sampled
variable; the final choice uses the conditional spacecraft payoff. SLSQP
converged for 17 of 19 pressure samples. The 20-bar product proposal failed the
packing/convergence gates; the 100-bar product search exhausted its 35-iteration
budget near a discrete sphere-count change. Neither is reported as an accepted
optimum. Successful samples took about 6–10 seconds and 10–20 iterations.

Selected hardware receives 2% volume/conductance and 5% residual-inventory
margins. An external scalar root solve sets the recurring initial temperature;
there is no hidden cycle iteration inside a design evaluation. The same hardware
was then integrated at 5 and 2.5 s resolution. Peak-pressure changes are below
0.012%, and terminal-temperature changes below 0.005 K. Full energy-port and mass
balances are retained. A product handoff removes enthalpy over a finite interval,
not mass instantaneously at unchanged temperature.

![Five-pass tank histories](storage_histories.svg)

Solar sizing replays the reference load history plus changed processing loads,
including added rotor spin-up and compressor rack-loss energy. It uses the
existing deployment law, sunlight, charge saturation, battery efficiencies and
power limits. Baseline replay reconstructs the original 289,331 m² array within
4 m². Candidate areas are 281,860, 290,930 and 283,366 m² after applying the matched
baseline correction. Minimum battery SOC remains about 36.7%; no battery credit
is taken. Extra positive heat receives a radiator allowance; existing warm
storage is retained. The reserve case's extra cycle heat would raise that store
by about 2.31 K if none were rejected during the coast.

These electrical and tank checks do **not** close the changed upstream gas,
valve, fin and warm-loop states. The original warm temperature history is still
prescribed, added coast capacity is uniformly scaled, half the small external
exchanger mass is provisionally allocated to the removed product process, and
new packages have not received a complete carrier/layout redesign. Product
handoff assumes a receiver that can accept the declining delivery pressure;
passive transfer into an equally pressurized recipient is not established.
Those limits are why the table says conditional payoff.

## Size compressors for their operating envelope

A compressor is sized for gas specific work, inlet volumetric flow and motor
power—not spacecraft or exhaust Δv. Existing cycle energy already used actual
compression work. This change reduces installed hardware and its rotor inertia,
without deleting the gas's actual compression energy.

For every saved flow point, the installed head/displacement pair must support
the existing provisional pump map,

\[
 Q_{required}\le S\left[1-(w/H)^2\right].
\]

Integer row counts are enumerated using the existing module, blade and motor
mass equations. Lower installed head can require more inlet displacement;
the calculation charges both. A saved-history screen is only a proposal—the
full coupled replay decides whether its new flow response still works.

| Collection bank | Original mass | Resized, original 600 s cutoff | Resized, 360 s cutoff |
|---|---:|---:|---:|
| 1 | 218.66 t | 143.73 t | 143.73 t |
| 2 | 105.12 t | 104.08 t | 86.54 t |
| 3 | 22.51 t | 22.51 t | 22.51 t |
| 4 | 8.97 t | 8.97 t | 8.97 t |

Bank 1's realized peak work is about 182 kJ/kg, while its old installed head
was 689 kJ/kg. Its proposal uses 358 kJ/kg and greater displacement. Bank 2 is
a different case: its maximum saved work, 677 kJ/kg at 409 s after perigee,
occurs at just **0.00000043 kg/s**. Paying hardware mass for this late residual
is not attractive. Stopping the collection banks at 360 s lets their head fall
without sacrificing a useful quantity of collected gas. The separate coast
train continues operating; it is not stopped at six minutes.

| Full coupled replay | Operating payoff | Status |
|---|---:|---|
| Original v1.0.2 | 415.400 days | Published reference |
| Resized collection banks; original cutoff | 399.153 days | Nominal and tighter checks pass |
| Resized collection/coast banks; 360 s cutoff | **395.343 days** | Nominal and tighter checks pass after one preload correction |

The coast bank also falls from 16.66 to 15.27 t. Its existing 0.1 Pa suction
cutoff is retained; more aggressive coast cutoffs gave little extra saving.
The selected full spacecraft is **2,318.17 t dry**, a reduction of 117.74 t
including the existing margin. It admits **99.9811%** of incident gas. Missed
collection is 0.157 kg, compared with an approximately 828 kg batch.

Two intermediate proposals failed the unchanged reserve recurrence gate by
small amounts; they were not accepted. Smaller hardware changes the receiver
volume, so the filling-pressure target is rescaled for the same incident batch
at the same orbit and pressure rating. Initial reserve gas was similarly
volume-scaled, then adjusted once by an additional factor 0.998684 from an
algebraic pressure-equilibrium estimate. This is an explicitly recorded initial
state change, not a relaxed constraint or free recurring propellant supply.

The final tighter replay has reserve drift −0.0372 kg, receiver gas drift about
10⁻⁹ kg, battery drift −67.16 MJ, warm-store drift +28.27 MJ, receiver filling
error +17.35 Pa and maximum rack enthalpy drift 339 J/kg. These pass the existing
physical gates. Nominal and tighter payoff differ by **0.000685 day**. Runs took
151 and 245 seconds, respectively. This is a feasible component-capacity result,
not a new all-variable global constrained optimum. No measured surge map,
low-Re blade efficiency or mechanical lifetime has been established by it.

The compressor result is a credible candidate to carry into v1.0.3. Product-only and shared storage still need coupled buffer/tank-layout
comparisons before declaring an improvement or freezing a new release. The
reserve-only coupled comparison above is now complete at its stated local scope.

## Evidence, references and reproduction

[comparison.json](comparison.json) contains the compact headline results;
[compressor_replays.json](compressor_replays.json) includes exact replay inputs,
failures and physical checks. [storage_selected.json](storage_selected.json)
records selected tank designs, power budgets and resolution checks. Pressure
searches, inputs and solver outcomes are retained in the three `*_results.json`
files. Full histories and caches are ignored under `.local-artifacts/`.

- [CoolProp mixture documentation](https://coolprop.org/fluid_properties/Mixtures.html)
  establishes the HEOS mixture framework used for density, enthalpy and entropy;
  it does not establish compressor or vessel performance.
- [NASA pressure-vessel sizing report](https://ntrs.nasa.gov/api/citations/19670023060/downloads/19670023060.pdf)
  provides pressure-vessel mass and material-strength context. The equations and
  explicitly stated allowables above are this investigation's calculations.
- [NASA composite pressure-vessel primer](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/20110008406.pdf)
  explains liner/overwrap and qualification concerns; it is not used to assign
  an optimistic composite specific strength.
- [NASA material-level testing](https://www.nasa.gov/centers-and-facilities/white-sands/material-level-testing/)
  provides context for material compatibility testing. Warm, oxygen-bearing
  compressed air is not automatically qualified by a tank mass calculation.

Run from the repository root using its local venv. Set
`OPENBLAS_NUM_THREADS=1` for consistent timings. Regenerate the ignored source
history if necessary, then run the independent studies:

```bash
.venv/bin/python -m investigations.storage_v1_0_3.prepare_reference
.venv/bin/python -m investigations.storage_v1_0_3.compressor_screen
.venv/bin/python -m investigations.storage_v1_0_3.coast_screen
.venv/bin/python -m investigations.storage_v1_0_3.trade --mode product --pressures 20 30 50 70 100 300
.venv/bin/python -m investigations.storage_v1_0_3.trade --mode reserve --pressures 3 5 10 30 100 300
.venv/bin/python -m investigations.storage_v1_0_3.trade --mode shared --pressures 5 10 20 30 50 100 300
.venv/bin/python -m investigations.storage_v1_0_3.validate_storage
.venv/bin/python -m investigations.storage_v1_0_3.compressor_replay --label compressor_full
.venv/bin/python -m investigations.storage_v1_0_3.compressor_replay --label compressor_full_tight --tight
.venv/bin/python -m investigations.storage_v1_0_3.compressor_replay --label both --coast
.venv/bin/python -m investigations.storage_v1_0_3.compressor_replay --label tail360 --coast --stop 360
.venv/bin/python -m investigations.storage_v1_0_3.compressor_replay --label tail_restored --coast --stop 360 --reserve-factor .998684
.venv/bin/python -m investigations.storage_v1_0_3.compressor_replay --label tail_restored_tight --coast --stop 360 --reserve-factor .998684 --tight
.venv/bin/python -m investigations.storage_v1_0_3.report
.venv/bin/python -m pytest -q
.venv/bin/python -m atmo_scoops.audit
```

The coupled candidates can be reproduced directly from the compact requests,
without retaining an optimization cache:

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.storage_v1_0_3.replay_coupled --case control
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.storage_v1_0_3.replay_coupled --case candidate
```

The final constrained searches used 38 evaluations / 4 iterations for the gas
case and 19 evaluations / 2 iterations for the final feasible-start valve case.
Those counts exclude earlier screening and restarts. Single nominal cycles took
roughly 150–300 seconds under the observed parallel load; tighter stored replays
also include trajectory serialization. Exact-cache repetition of the completed
valve search took 4.3 seconds and returned the identical endpoint. This is cache
reuse, not a claim that new physical designs solve in four seconds.

The complete starting vectors, scaled bounds, finite-difference increments and
solver termination records are in `coupled_comparison.json`. To repeat the
searches from their recorded seeds:

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.storage_v1_0_3.branch_optimize --architecture gas --label reproduce_gas_search --x '[1,0.7772186884311386,1.1121096686011436,0.9997095340363716,0.853,340,0.013282458255547653,1.1143105615295017,1.0990821066553436,1.1199903225925938]' --maxiter 12 --budget 120 --workers 4 --payoff-tolerance-days .05
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.storage_v1_0_3.branch_optimize --architecture valve --label reproduce_valve_search --x '[1,0.780307042545432,1.001637396851587,0.9949771616164083,0.8399236413630086,333.5719662784672,-0.0003499493962101615,1.179482192019519,0.997404105696723]' --maxiter 6 --budget 60 --workers 4 --coordinate-scales '[0.1,0.3,0.01,0.1,1,0.1,0.3,0.001]' --payoff-tolerance-days .05
```

Replay labels refuse to overwrite existing local results. Use a fresh local
artifact directory or a distinct label for independent repetition. The repository validation passed **582 tests** and the cycle conservation,
resolution and Kepler audit. Small
platform/property-library differences should be assessed against the saved
checks rather than expecting bit-identical JSON or timings.
