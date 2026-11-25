# Bounded numerical workflow

Issue #21 standardizes the demonstrated explicit feasible-start procedure.
It does not alter cycle physics or promise convergence of every future problem.

```sh
PYTHONPATH=. .venv/bin/python investigations/reduced_optimization/workflow.py \
  --source results/transient/reduced_optimization/dynamic_skin \
  --evaluation 25 --fill-residual-Pa 22 \
  --output results/transient/reduced_optimization/new_bounded_run \
  --seconds 900 --evaluation-seconds 300 --max-evaluations 20 --maxiter 5
```

Use a fresh output directory. The source supplies explicitly measured derivatives;
its model hash must match the active model. An ill-conditioned closure Jacobian or
out-of-bounds correction stops before simulation. The three temporary restoration
coordinates are reserve mass, reserve temperature and pressure target. Rack mass
and perigee stay fixed during this one correction. All five coordinates are then
released to SLSQP. When pressure becomes a true prescribed hardware-sizing input
in #22, the restoration coordinate set must change rather than silently adjusting
that design choice.

The workflow performs, visibly and in order:

1. One measured-Jacobian correction and one forward-cycle seed verification.
2. A bounded SLSQP solve, including all forward difference probes in its evaluation
   budget. Default 20 candidate evaluations and five iterations in this wrapper.
3. One independent tighter forward replay, only after constrained success.

The total wall-clock limit covers all three phases. Timeouts kill the process
session, including probe workers. Each phase has a log, command, status and elapsed
time in `workflow.json`. Seed verification and final replay are additional to the
search evaluation count. A cache hit does not trigger another physical integration.
Direct use of `run.py` now also has `--max-evaluations` (default 40) and bounded
worker waits, but the wrapper is required for a whole-workflow wall-clock bound.

Compilation errors and worker failures are recorded with coordinates, phase and
elapsed time. They stop the search; they are not replaced with invented objective
values. Bound-aware probes handle intervals narrower than a nominal difference
step. Successful solver termination is insufficient unless the selected physical
and guarded constraints also pass. The original finite tolerances remain intact.

## Validation and limits

Regression tests exercise the actual SLSQP contiguous-gradient interface,
in-bound probes, configuration-error persistence, singular restoration rejection,
process timeout and nonzero-exit rejection. The independent fresh replay of the
unchanged physical design is saved in `issue21_replay`; it is a replay, **not a new
optimizer solution**. The prior dynamic-shear solve remains the optimization
reference. Existing measured resolution/gradient investigations remain applicable
because these changes do not modify the physical model.

The wrapper makes interruption and failure bounded and diagnosable. It does not
eliminate them. If a run exhausts its budget, retain that outcome and inspect the
scaled sensitivities, active constraints and physical parametrization before
spending another budget. Do not relax capture or closure tolerances to finish.

## Completed end-to-end regression

`issue21_workflow` completed all three phases in **265.61 seconds** under a
480-second budget: restoration 2.22 s, SLSQP 5.13 s, fresh replay 258.26 s.
Restoration/search reused exact-input archived cycles from the unchanged model;
SLSQP itself ran again and succeeded in one iteration / nine evaluations. The
replay was a fresh integration and returned **279.0437067296 days**, with every
original constraint passing. This is a workflow regression, not a new design
optimization. A separate earlier fresh replay returned the identical result.

The named manifests, configurations, summary and workflow records are committed.
Duplicate full trajectories and console logs from these two validation runs are
local regenerable artifacts; the canonical full trajectory remains under
`dynamic_skin_closed/replay.json.gz`.
