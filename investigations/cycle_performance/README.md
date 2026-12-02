# Forward-cycle cost and reporting-only cleanup

The input is the feasible 9 m turbulent-envelope candidate at
`investigations/turbulent_skin/comparison_selected.json`. This investigation
measures one forward cycle, not the entire constrained optimizer. Numerical
settings, property backend, physical equations and acceptance gates are fixed.

The baseline profiler recorded **127,369 rate-function calls**, including
**108,703 solver RHS evaluations**, and **1,905 numerical Jacobian builds**.
Approximately 63.6 of 149.1 instrumented seconds lie in those Jacobian builds.
Cumulative profile entries overlap and must not be added together. Profiling
adds significant overhead; use the separate unprofiled timings for speed claims.
The baseline retains 18,666 accepted/output history points even with `samples=401`:
reducing that argument alone does not remove integration steps or most diagnostics.

The small implemented cleanup:

- Compute the fixed 300 K vacuum-regularization reference once per candidate.
- Compute report-only rack flow diagnostics at accepted/output states, not at
  every internal solver trial and finite-difference perturbation.
- Return the derivative directly for solver calls, skipping construction of the
  large diagnostic dictionary. All accepted-state histories, thermal maxima,
  pressure-loss diagnostics, closure residuals and conservation checks remain.

[Paired timing and exact comparison](benchmark.json) records **87.14 → 79.25 s**,
a **9.06% elapsed-time reduction** (1.10× throughput) in the single measured pair.
The comparison requires identical accepted times, full numerical histories,
physical state, every closure/margin/audit and ledger, product and dry mass.
Before source is commit `88b6623`; fingerprints identify both implementations.
This is an arithmetic-preserving implementation cleanup, not a reoptimization
or permission to relabel old solver evidence with a new source fingerprint.

## Larger opportunities, in priority order

1. A conservative structural or analytic Jacobian could reduce the roughly half
   of solver RHS calls currently used to estimate derivatives. Build its
   dependency structure from the equations across operating modes; do not infer
   permanent zeros from one observed state. Check against numerical derivatives
   and the existing event/closure/conservation regressions.
2. Reduce allocation and repeated interpolation in thermodynamic state decoding
   and compressor work. The current candidate **already uses the HEOS spline
   table**; simply proposing tabulation would repeat completed work. Preserve
   property interpolation and real-fluid fallback semantics.
3. Separate high-resolution publication output from optimizer output only after
   retaining physical-limit checks at accepted solver points. Cosmetic downsampling
   cannot be allowed to miss a material peak or feed interruption.

No numerical tolerances or physical constraints were relaxed. No large-Jacobian
rewrite or promised speedup from it is included in this checkpoint.

## Reproduction

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.cycle_performance.run sample
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.cycle_performance.run profiled --profile
```

To compare implementations, run `before` with the earlier physical package and
`after --compare before` with the changed package in the same environment.
Full trajectories and `.prof` dumps stay in ignored
`.local-artifacts/performance_audit/`. Only compact profile/timing summaries and
these scripts enter source. Timings are single paired observations, not a
statistical throughput benchmark.
