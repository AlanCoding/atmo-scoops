# Doubling and quadrupling sheet thickness and clearance

**Both larger-sheet cases converge in bounded constrained searches and pass
independent tighter replays.** Under this model, their operating payoff rises
from **278.56 days** to **310.57 days (2×)** and **566.24 days (4×)**. The larger
passages reduce local resistance at a fixed flow state, but the lost surface
area and conductance require much more material. This is an isolated sensitivity
study, not a selected replacement design or a global optimum.

## Comparison contract

Issue #20 originally referenced retired case 72. This study deliberately uses
the verified **valve-only pressure-family checkpoint**, not the old boosted
reserve. The exact source is
[`pressure1025/replay.json.gz`](../../results/transient/coupled_sizing/pressure1025/replay.json.gz).
It is an exploratory 278.56-day case, not the published 306.4-day v1.0.1.

Every full sheet thickness and clear gap is multiplied by 1, 2 or 4. The five
stage differences, four offset rows, rack mass fractions, materials, diameter,
L/D, apogee and nominal compressor suction/head allocation remain fixed.
The four search coordinates are **batch, total rack mass, initial reserve mass
and initial reserve temperature**. Motors and extensive power/processing
capacities follow the existing batch-sizing law, and perigee is obtained by
column inversion. This replaces the historical all-23-coordinate proposal with
the current tested grouped optimizer; it does not claim all remaining hardware
degrees of freedom were independently optimized.

The reserve partition remains 106.63 m in this comparison. That is especially
restrictive for the lower-throughput 4× case, and is not a newly optimized
reserve. The common cooler mechanism-volume law sizes a hatch buffer when the
racks outgrow the original one-metre allowance; the added length is debited
from the main receiver. No package volume is silently discarded.

## Closed-cycle comparison

| Quantity | 1× source | 2× thickness/gap | 4× thickness/gap |
|---|---:|---:|---:|
| Operating payoff, days | 278.56 | 310.57 | 566.24 |
| Dry mass, tonnes | 13,725 | 15,290 | 18,617 |
| Net new liquid/pass, kg | 3,628 | 3,625 | 2,421 |
| Total rack material, tonnes | 455 | 1,637 | 7,089 |
| Rack envelope, m³ | 2,954 | 10,633 | 46,039 |
| Physical deployed rack area, m² | 106,699 | 192,058 | 415,774 |
| Main receiver gas volume, m³ | 86,069 | 78,078 | 48,876 |
| Perigee, km | 84.999 | 85.006 | 87.321 |
| Compressor shaft energy, GJ/pass | 7.52 | 6.93 | 4.56 |
| Rack-friction electricity, GJ/pass | 1.241 | 0.974 | 0.860 |
| Coast processing electricity, GJ/pass | 35.32 | 35.20 | 23.53 |

The lower total energy in the 4× column accompanies **one-third less product**.
It is not an equal-throughput efficiency improvement. Complete per-stage
temperatures, dimensions, loss ratios, closure and additive mass breakdowns are
in [`results.json`](results.json).

| Physical rack flow depth | 1× | 2× | 4× |
|---|---:|---:|---:|
| Front SiC | 3.58 m | 12.88 m | 55.79 m |
| Aluminum 2 | 0.224 m | 0.808 m | 3.498 m |
| Aluminum 3 | 0.115 m | 0.414 m | 1.792 m |
| Aluminum 4 | 0.096 m | 0.346 m | 1.497 m |
| Receiver aluminum | 0.217 m | 0.799 m | 3.532 m |

With unchanged rack mass/depth, the 2× and 4× trials miss about 15.3% and 42.3%
of incident air respectively. Their diagnostic payoff numbers are **not feasible
payoffs**. Scaling initial rack inventory as s² supplies approximately the old
continuum UA and gives a useful restoration seed, rather than a claimed optimum.
At fixed inventory, simultaneous thickness/gap scaling preserves porosity but
reduces broad-face area by 1/s and continuum UA approximately by 1/s².

## Solver and physical qualifications

Fresh four-coordinate derivatives are measured separately for each geometry.
The final 2× SLSQP solve takes two iterations/three function values and hits
the **upper local batch** and **lower local rack-mass** bounds. The 4× solve
takes four iterations/four function values and hits the **upper local batch**
bound. Their exact bounds, full input vectors, rejected restoration trials,
solver termination and all physical residuals are saved under
[`2/optimization`](../../results/transient/plate_scale/2/optimization/) and
[`4/optimization`](../../results/transient/plate_scale/4/optimization/).
The independent acceptance records are each folder's `validation.json`.
Neither budget-limited earlier attempt is labeled convergence.

The original physical closure thresholds are unchanged. Each selected candidate
is independently integrated at rtol 1e-9 and a 2.5 s maximum step, compared with
1e-8/5 s in the search. This study also preserves the original thermal-spacing
approximation and **power-only friction charge**. Front low-pressure-tail
diagnostic pressure loss can exceed inlet pressure in all three cases; a
positive numerical feasibility flag under this approximation is not proof of
hydraulically achievable flow. See [the independent channel study](../channel_hydraulics/README.md).

The compressor blade-count discrepancy identified in
[#30](https://github.com/AlanCoding/atmo-scoops/issues/30) applies to this frozen
comparison source as well. These exact results retain the old equation hash;
they must not be relabeled as results of a corrected compressor model. No
published design, scale drawing or reference configuration is changed here.

## Reproduction

Use the local venv and run from the repository root. `run.py` generates the
unchanged-inventory and equal-UA seeds; `restore.py` performs explicit bounded
outer closure corrections; `probes.py` measures new local derivatives.
`coupled_sizing.local` performs the nonlinear constrained search with complete
forward-cycle values. Each input receives one cycle, not hidden cycle shooting.

The accepted search commands use:

```sh
.venv/bin/python -m investigations.coupled_sizing.local --folder results/transient/plate_scale/2/optimization --max-evaluations 5 --guarded-closure --scaled-coordinates
.venv/bin/python -m investigations.coupled_sizing.local --folder results/transient/plate_scale/4/optimization --max-evaluations 5 --guarded-closure --scaled-coordinates
.venv/bin/python -m investigations.plate_scale.report
```

`selected_config.json` and `family.json` retain the full fixed and optimized
inputs. Live caches require the exact physical source. Historical manifests
retain the source archive and independent validation without pretending that
an older result has been replayed under later equations.
