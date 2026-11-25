# Apogee with scheduled coast hardware

The local constrained search selects **1,900 km apogee** and approximately
**276.876 days operating-orbit payoff**, versus 278.558 days at 2,000 km. It hits
the declared 1,900 km lower boundary; this is not a global apogee optimum.
A separately restored 2,100 km continuation gives 280.468 days.

| Quantity | 1,900 km, local search | 2,000 km, source | 2,100 km, continuation |
|---|---:|---:|---:|
| Perigee, km | 85.1164 | 84.9992 | 84.8679 |
| Dry mass, tonnes | 13,821.36 | 13,725.15 | 13,679.52 |
| New useful liquid per pass, kg | 3,638.52 | 3,627.94 | 3,627.56 |
| New useful liquid per day, kg | 49,918.93 | 49,272.13 | 48,773.84 |
| Payoff, days | 276.876 | 278.558 | 280.468 |
| Captured fraction | 99.9784% | 99.9704% | 99.9110% |
| Minimum propulsion feed / demand | 1.0726 | 1.0444 | 1.0190 |
| Receiver peak, Pa | 5,142.95 | 5,117.92 | 5,117.91 |

The shorter orbit needs larger installed coast equipment but produces more per
day. Longer coast does reduce ratings; it does not win this small conditional
comparison. Receiver fill is allowed within the existing physical tolerance:
the selected point uses +25 Pa of the ±50 Pa acceptance band. Its tighter
optimizer guard is ±25 Pa, alongside ±0.05 kg per reserve species and ±0.5 MJ
reserve energy. The source and 2,100 km case are restored much nearer zero.
Their different use of allowed closure margin is disclosed rather than hidden.

![Coast pressure, charge and thermal recovery](histories.png)

## What changes with apogee

`worksheet.resize` sizes processing flow, plant/coast-compressor power and
exchanger conductance against the actual coast interval. Solar area preserves
the source's gross energy margin under finite deployment and the **existing
planar eclipse geometry**. Warm radiator area preserves integrated exposed area
against scaled duty. Battery and warm-store capacities retain per-cycle margins;
peak bus and battery power are recomputed. This is a transparent retained-margin
worksheet, not a separate optimum of every installed capacity.

The four constrained coordinates are apogee, a common batch/rack/hardware scale,
initial reserve mass and reserve temperature. Diameter, L/D=10, rack fractions,
plate geometry, Isp and burn duration stay fixed. The source's internally sized
106.63 m reserve is held for this conditional experiment. Each candidate derives
perigee from the integrated atmospheric column, compiles its hardware, and runs
one full cycle. No candidate iterates itself through repeated orbits.

Compressor module/row topology stays fixed inside the 1,900–2,000 km local
family. The 2,100 km continuation uses its separate coast-bank topology. The
observed peak pressure is checked against the target; setting a target does not
prescribe the integrated gas state.

## Numerical evidence and the constraint correction

The unchanged 2,000 km input reproduces its source. Derivatives use measured
apogee and batch perturbations plus explicitly transported reserve sensitivities.
The local closure matrix condition number is 7.55. Returned nonlinear values
always come from the transient, not the affine proposal.

An exact-equality attempt repeatedly refined already physically acceptable
cycles and was deliberately stopped; an earlier external interruption is saved
separately. A subsequent six-evaluation attempt used physical bands but still
backtracked. Its receiver row contained an absolute error with a frozen one-sided
derivative. Crossing zero changed the derivative's meaning. The corrected
coordinator uses separate signed upper/lower receiver bounds, just as the other
periodic states already do. **No physical tolerance was loosened.**

The corrected SLSQP run reports successful termination, two iterations and three
candidate values (one cached, two new integrations). Its independent tighter
replay and every original physical constraint are checked by `checkpoint.py`.
Failed/interrupted attempts remain named evidence; none is a claimed optimum.
The finite-difference objective accuracy is a local approximation, not a claim
of exact stationarity or global optimality.

Reproduce the stored map, constrained solve, tighter replay and report:

```sh
PYTHONPATH=. .venv/bin/python investigations/apogee_sizing/build_map.py
PYTHONPATH=. .venv/bin/python investigations/coupled_sizing/local.py \
  --folder results/transient/apogee_sizing/optimization --use-map \
  --guarded-closure --max-evaluations 6
# Replay exact selected x with evaluate.py --tight, then:
PYTHONPATH=. .venv/bin/python -m investigations.coupled_sizing.checkpoint \
  results/transient/apogee_sizing/optimization
PYTHONPATH=. .venv/bin/python investigations/apogee_sizing/report.py
```

Exact configuration, selected and tighter trajectories, termination, closure,
conservation, module counts, deployment delays, sunlight availability and the
complete mass/volume tables are in `results/transient/apogee_sizing/`.
The 2,100 km point is ordinary-resolution continuation, not a separately optimized
or tighter-replayed endpoint. Published v1.0.1 is unchanged. None of these values
includes circular-apogee delivery or qualifies the leading edge, structure,
compressors or deployment hardware. The separate orbit audit examines the
sun-synchronous atmospheric-velocity and illumination assumptions.
