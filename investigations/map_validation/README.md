# Component response maps and matched constrained searches

**Fresh local sensitivities produced a converged, replayed constrained result;
transporting the older matrix exhausted the same search budget.** The maps are
useful for proposing and comparing candidates. This experiment does not support
using their estimated closure as proof of feasibility, or promise fewer new
integrations from derivative reuse.

The selected fresh-matrix design gives **278.525985 days operating-orbit payoff**
in the tighter replay, with **99.97967% capture** and **1.04884 minimum propulsion
feed/demand**. It hits the local upper total-rack bound. This is another
conditional numerical checkpoint, not a replacement for published v1.0.1 or a
physically qualified rack optimum.

## Boundary contracts and additive accounting

`components.py` defines three interacting groups: compressor/cooler chain,
receiver/process, and propulsion/power. Each consumes time-dependent boundary
states and outputs flow, enthalpy, inventory, power and thermal histories. Shared
structure and contingency remain explicit. Every dry-mass component belongs to
exactly one accounting group; any new unassigned component fails reconciliation.
The grouping is not permission to size each compressor greedily or independently
credit the same solar, battery, radiator or reserve mass twice.

The local output table includes every compressor bank's electricity, five rack
and gas temperature peaks, receiver volume/pressure, product, plant electricity,
reserve closure, impulse, peak thrust power, charge, warm temperature and shared
hardware. Controlled one-coordinate perturbations build additive sensitivities.
The complete nonlinear cycle supplies the objective and constraints for every
accepted search candidate. There is no hidden cycle-to-cycle iteration.

Two full-cycle points excluded from fitting test the original pressure-family
map. Their observed errors reach **0.1013 day** in payoff, **1.4545 Pa** in receiver
fill and **0.84594 kg** in reserve periodic inventory. The latter exceeds the
physical closure tolerance by several times. A good payoff approximation is
therefore not a good closure certificate. These are observed local errors, not
rigorous or statistical uncertainty bounds.

`map.predict` refuses changed equation hashes and extrapolation outside the
sampled bounding box. Even inside it, corners have not all been sampled.
`calibration_status` compares held-out closure errors with conservative refresh
thresholds; this map explicitly requires fresh local derivatives. Neither API
can return a certified-feasible design. Corrections near zero inventory use
additive residuals, not unstable ratios or one universal payoff multiplier.

## Equal-freedom experiment

Both searches use the same measured starting state, same bounds, same four
coordinates and same original cycle acceptance: batch scale, total rack scale
with fixed five-stage fractions, reserve initial mass and reserve temperature.
They have the same six-candidate cap. The affine initial proposal is part of each
method and is not a claimed nonlinear result. Both use the signed physical bands
introduced in the [apogee checkpoint](../apogee_sizing/RESULTS.md).

| Quantity | Fresh local matrix | Transported matrix, refreshed value anchor |
|---|---:|---:|
| Additional calibration integrations | 4 | 0 |
| Candidate values returned | 4 | 6 |
| New candidate integrations | 4 | 5; one cache hit |
| Failed forward integrations | 0 | 0 |
| Closure-submatrix condition number | 8.25 | 8.45 |
| Raw optimizer result | Success, 3 iterations | Explicit evaluation budget reached |
| Selected ordinary payoff, days | 278.525942 | **No selected converged result** |
| Independent tighter replay | 278.525985 days | Not promoted/replayed |

The fresh method uses nine new integrations including replay. The reused method
uses five new integrations and does not complete the constrained solve within
its allowance. Its best returned point satisfying the *original* physical gates
is 278.480522 days, but that is not a converged optimum or a tighter-replayed
checkpoint. The difference is smaller than the held-out objective error. Do not
use it to claim a preferred rack allocation or superior design.

The transported search repeatedly revisited a boundary while reserve closure
predictions were inaccurate. This is distinct from an ODE stall or physical
infeasibility: **every forward call completed**. There is no evidence here that
more blind backtracking is preferable to measuring the local matrix again.
Likewise, a moderate condition number does not make a stale derivative accurate.
The original acceptance wish that maps must save evaluations is an experimental
hypothesis; this comparison rejects that shortcut for closure polishing while
retaining the bounded proposal/validation workflow.

## Reproduction and scope

```sh
# Builds/validates output maps; regenerates missing ignored histories if needed.
PYTHONPATH=. .venv/bin/python investigations/map_validation/report_maps.py --regenerate-missing
# Four fresh probes at the shared measured seed.
PYTHONPATH=. .venv/bin/python investigations/map_validation/run_probes.py
PYTHONPATH=. .venv/bin/python investigations/coupled_sizing/local.py \
  --folder results/transient/map_validation/pressure1025 --guarded-closure --max-evaluations 6
# Prepare and run the explicitly approximate transported comparison.
PYTHONPATH=. .venv/bin/python investigations/map_validation/compare.py
PYTHONPATH=. .venv/bin/python investigations/coupled_sizing/local.py \
  --folder results/transient/map_validation/reused --use-map --guarded-closure --max-evaluations 6
# This last run is expected to report its budget failure, not success.
PYTHONPATH=. .venv/bin/python investigations/map_validation/report_comparison.py
.venv/bin/python -m pytest -q tests/test_response_maps.py
```

The tighter replay uses the exact selected physical input with rtol=1e−9 and
maximum step 2.5 s, compared with 1e−8 and 5 s during the search. Its payoff shift
is **0.0000435 day**, below the predeclared 0.001-day gate. All original closure,
conservation, capture, feed, power, thermal and packing checks pass.
The selected inputs, both termination logs, all candidate summaries, output
maps and full selected/replay trajectories are retained in
`results/transient/map_validation/`. Per-evaluation caches remain ignored.
A cache row without its matching trajectory now triggers recomputation.

No new physical capability or surrogate payoff is substituted for the main
model. Subsequent architecture changes need new boundary samples and their own
transient replay; this four-dimensional table is not an all-design emulator.
