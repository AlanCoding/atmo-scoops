# A 9 m package layout in the constrained cycle

**The constrained candidate remains feasible after paying for an intact
coast-compressor bay and radiator transfer. Operating-orbit payoff is about
450.00 days**, compared with 448.47 days before the layout correction. This is
still a deployable-cooler development candidate. It does not finalize v1.0.2 or
credit an ammonia loop that has not yet been integrated.

## What the layout changes

The previous total-volume calculation left a 0.865 m annulus around the main
receiver. The six coast-compressor modules have square envelope widths of
approximately 1.09–1.29 m. Their rotors fit that annulus; their **whole installed
module envelopes do not**. Flattening their boxes to preserve volume would have
concealed the problem.

The new layout puts those six intact modules in parallel in a forward machinery
bay. Its final **8.94 m length** is the longest bank's actual envelope plus 0.25 m
clearance at each end. A **1.99 m diameter** axial transfer duct passes between
them. The compiler deducts bay length from the main receiver, removes coast
module volume from the annular charge, adds duct inventory to receiver gas, and
charges about 282 kg of duct pressure wall/support. It does not count a second
coast compressor or a thruster-reserve booster.

The transfer duct uses four times the last dive bank's nominal suction area at
100 m/s. It is a generously sized, lumped connection; its detailed manifold
losses/transients are not resolved. The package construction checks that every
coast-module corner clears the duct and bore. Remaining equipment is partitioned
into declared **0.65 × 1.35 m** cross-section cells around the receiver. Those bulk
packages still require real modular designs; only the coast modules have retained
indivisible dimensions in this construction.

![Stowed scale and sections](layout.svg)

| Axial region | Start | End |
|---|---:|---:|
| Four gas/rack/compressor stages and hatch buffers | 0 m | 46.58 m |
| Coast-compressor bay | 46.58 m | 55.53 m |
| Main receiver and annular packages | 55.53 m | 314.29 m |
| Valve-only propulsion reserve | 314.29 m | 540 m |

The main receiver radius is **3.391 m** inside a **4.259 m** bore. The annular
allowance is **5,366.95 m³**. Packages excluding the separate coast bay occupy
**2,759.85 m³**; dividing by the existing 0.70 installation fill factor charges
**3,942.64 m³**, or **73.46%** of the allowance. Of 765 discrete cells, 648 are
occupied; all **4,533 relevant box pairs** pass the collision check. A positive
angular-sector margin permits separate radial extraction without intersections
between the idealized envelopes. Later carrier redistribution is a separate
kinematic problem, not proved by that extraction test.

[The compact register](layout_summary.json) gives every system's mass, raw package
volume and axial range. Running `report.py` also produces a full box register and
Blender-importable OBJ under ignored `.local-artifacts/packing_9m/`.

## Solar and radiator endpoint geometry

Two coplanar solar wings provide the selected **529 m square-equivalent area**.
Each wing spans about 529 m axially and 264–265 m transversely. Folded packages stay
beside the receiver; carriers first extract, redistribute and then unfold the
surface. The calculated maximum carrier path is **333 m**, inside the existing
529 m clearance allowance. The current two-length solar rule therefore pays
**105.8 seconds each way**, including 52.9 seconds without exposed solar area.

The warm radiators occupy two approximately **54.7 m square** panels outboard of
the solar wings. The longest constructed carrier path is **389 m**. We allocate
400 m of folded translation, then the existing square-area unfolding distance.
The cycle now pays **47.7 seconds each way**: 40 seconds with no exposed area,
followed by 7.7 seconds of exposure growth. Folding reverses that sequence.
The delay has negligible payoff effect here because deployment finishes before
most coast processing, but it is explicitly paid rather than assumed away.

![Coast endpoint layout](deployment_concept.svg)

The ideal zero-thickness endpoint surfaces have no mutual projected overlap for
a Sun direction normal to their common plane. This removes the earlier radial
fan's severe self-shadowing. It is **not** a qualification of supporting booms,
fluid hoses, harnesses, drive power, attitude, carrier collision avoidance or
other deployed racks. Existing generic mechanism/areal masses remain capability
assumptions; no optimized structural design is claimed. Radiation retains the
existing environment/view-factor assumption. The front and interstage rack
motions still need integration with this endpoint layout; the downstream ammonia
architecture will change those requirements substantially.

## Constrained numerical result

| Quantity | Previous 9 m candidate | Package-constrained candidate |
|---|---:|---:|
| Operating-orbit payoff | 448.47 days | 450.00 days |
| Outside diameter | 9 m | 9 m |
| Length | 540 m | 540 m |
| Perigee | 82.976 km | 83.072 km |
| Apogee | 2,000 km | 2,000 km |
| Dry mass | 2,378.17 t | 2,345.41 t |
| New liquid per orbit | 390.37 kg | 383.69 kg |
| Admission fraction | 99.98382% | 99.98340% |

Less receiver capacity reduces the full incoming batch and raises perigee.
The grouped hardware correspondingly becomes smaller, but product falls slightly
faster than dry mass. That explains the approximately **1.53-day penalty**.
The admitted fraction retains the original small tail allowance; the model has
not silently accepted grossly incomplete collection. Thrust-feed, pressure,
material, power, packing, conservation and periodicity checks remain enforced.

The five independent coordinates remain **L/D, batch scale, total rack multiplier,
initial reserve-mass factor and initial reserve temperature**. Rack mass fractions
are fixed. Capacity grouping, valve-only reserve and the 2,000 km apogee are held
choices. The three solved equalities are receiver-fill pressure and reserve mass
and energy recurrence. Separate material inequalities avoid a minimum-over-banks
kink. **L/D still hits its upper bound of 60**; this is not a finite optimum in
length or a selected Blender release.

SLSQP reports successful termination with actual forward-cycle evaluations and
fresh measured derivatives. The final deployment refinement took **one cycle,
about 86 s**, after one seed and five derivative probes (about 131–132 s each
when run concurrently with validation). A single nominal cycle takes about 82 s.
Those are different timings: the whole constrained investigation is not an 86 s
job. No candidate internally iterates its cycle to closure.

[Solver termination](deployment_termination.json),
[selected inputs/result](deployment_selected.json),
[policy](deployment_policy.json), [response matrix](deployment_response.json), and
[tighter replay](cycles/deployment_tight.json) retain compact evidence. Full
trajectories remain ignored and reproducible. The tighter replay is the acceptance
check; its comparison is recorded in [validation.json](validation.json).

## Reproduction

Use fresh names when replaying with changed equations. Each saved result contains
its complete inputs, five coordinates and model fingerprint.

```
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.packing_9m.run --source investigations/packing_9m/cycles/deployment_seed.json --name replay_seed
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.packing_9m.optimize probe --base replay_seed --prefix replay_probe --index 0
# Repeat the preceding command for indices 1, 2, 3, 4 (independent probes).
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.packing_9m.optimize optimize --base replay_seed --prefix replay_probe --label replay --temperature-buffer-K .1
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.packing_9m.run --source investigations/packing_9m/replay_selected.json --name replay_tight --tight
MPLCONFIGDIR=/tmp/atmo-mpl OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.packing_9m.report
.venv/bin/python -m pytest -q
.venv/bin/python -m atmo_scoops.audit
```

The report defaults to the saved `deployment_selected.json`; use its `--source`
argument to regenerate figures for a different replay result. The published v1.0.1 is unchanged.

The [fin recovery investigation](../fin_recovery/README.md) supplies the component
physics for the next ammonia step. Its fixed downstream stores, plumbing,
reservoirs, protection flow and colder heat rejection must be compiled and closed
before repeating this packing/sizing process for the actual v1.0.2 architecture.
