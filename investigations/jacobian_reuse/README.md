# Persisted response Jacobians — first increment

This investigation starts [#41](https://github.com/AlanCoding/atmo-scoops/issues/41).
The accepted v1.0.2 design and its physical acceptance gates are unchanged.
This is the **outer** response matrix `dF/dx`: eight design coordinates and
135 objective, equality and inequality outputs. It is neither the internal
ODE Jacobian nor an objective Hessian.

## Measured result

The same constrained SLSQP search converged in both arms, with identical
matrices, accepted endpoint and two solver iterations. The compact
[comparison record](results.json) retains the inputs, checks and provenance.

| Restart data available | Search wall time | New cycle integrations | Payoff |
| --- | ---: | ---: | ---: |
| Candidate records; missing derivative probes; fresh Jacobians | 508.13 s | 16 | 415.399729 days |
| Same records plus the first exact-point Jacobian | 274.64 s | 8 | 415.399729 days |
| Complete evaluation cache; no persisted Jacobian | 17.84 s | 0 | 415.399729 days |

The matrix reduced wall time by **45.95% (1.85×)** in the compact-restart
comparison. This is one sequential paired measurement, not a statistical
timing study or a general 46% speedup for changed designs. Existing complete
evaluation caching remains faster than reconstructing missing simulations.
None of these timings includes the earlier cost of creating the cached data.

One independent 10-cell replay, with `rtol=1e-9` and maximum step 2.5 s,
validates the identical endpoint shared by all three runs. It gives
**415.400355 days**, **99.98484% collection**, maximum solid recurrence error
**0.45079 K** and coolant recurrence error **0.08848 K**. The largest normalized
equality magnitude is 0.001662 and the minimum normalized inequality is
−0.001759, within the unchanged 0.002 search acceptance tolerance. The separate
cycle physical gates pass. Nominal endpoints have no numerical step-window
bound hits; discrete packing uses 74.25% of its allowance without package
collisions. No new design or physical-model qualification is claimed.

## Implemented boundary

`ammonia_fins.release` accepts an optional `--jacobian-cache DIRECTORY`.
Without it the existing fresh finite-difference procedure remains the default.
The cache stores named coordinates/outputs, units and scaling identities,
anchor inputs and output values, finite-difference steps, compiled probe-input
hashes, and the response matrix. A checksum guards accidental corruption.
Source/property-library/integrator/geometry changes invalidate reuse. The source
fingerprint is deliberately conservative; even an unrelated investigation Python
edit currently invalidates it.

This validity check applies to the **matrix** cache. The pre-existing cycle
record cache does not record every property-library/environment identity.
After such a change, discard those old cycle records and revalidate the seed;
do not treat reconstructing a matrix from them as fresh physical validation.
The measured comparison uses one unchanged, independently replayed environment.
Unifying those provenance rules is part of the remaining system-change work
in #41.

Reuse requires an **exact** input point and output anchor. A different point,
changed scaling, changed probe geometry or invalid entry causes fresh finite
differences. Each SLSQP line search retains the requested matrix, while actual
forward-cycle values decide feasibility. Existing half-step slope checks,
closure gates, budgets and convergence criteria remain in force. No transported
derivatives or surrogate feasibility values are implemented.

## Why nearby reuse needs separate validation

Offline transport of the first saved matrix to the next design point predicts
payoff to about **0.0000474 day**, but misses a normalized battery inequality by
**0.00997**. That is larger than the optimizer's 0.002 final margin tolerance.
Small payoff prediction error is therefore insufficient evidence for safe
closure prediction. The next matrix must be refreshed in this first increment.

## Matched restart experiment

Both arms start at the same previously feasible eight-coordinate point near
the accepted orbit solution. They have identical bounds, physical gates,
half-step checks, eight workers, a 32-point evaluation budget, one local search
stage and at most four SLSQP iterations.

Both receive the same 142 saved exact candidate/half-step records. Sixteen
full-step derivative-probe records are removed from **both** arms. The reuse
arm additionally receives only the first anchor's matrix, reconstructed and
checked element-for-element against the archived matrix. Thus the baseline
must recalculate the missing derivatives, while reuse can skip that first set
of eight integrations. New requested matrices still require fresh simulations.
Runs are sequential to avoid competing for the same CPUs.

This measures restarting from a **compact derivative snapshot after probe
records have been discarded**. It does not establish a speed benefit over a
fully populated existing evaluation cache: that cache can already reconstruct
the same Jacobian without integrating. Nor does it establish speedups after a
system change, which intentionally invalidates this exact cache. Initial matrix
construction is a cost paid by the earlier run, not free work.

All full cache records, response bundles and timing logs stay under ignored
`.local-artifacts/jacobian_reuse/`. Only compact input/evidence records belong
in source control. Nearby-point transport, dependency-aware partial refresh
and the compressed-storage pressure use case remain further work in #41.

## Reproduction

The compact `seed.json` retains the exact starting inputs, loop specification,
allocation and feasible baseline record. The archived campaign used for this
measurement can be regenerated; its many evaluation records are not required
in git. From a checkout with the matching physical-equation fingerprint and
an empty `.local-artifacts/jacobian_reuse/` directory:

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.jacobian_reuse.benchmark bootstrap
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.jacobian_reuse.benchmark prepare
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.jacobian_reuse.benchmark fresh
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.jacobian_reuse.benchmark reuse
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.jacobian_reuse.benchmark warm
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.jacobian_reuse.benchmark validate
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.jacobian_reuse.report
```

`bootstrap` performs the source campaign and is an additional, potentially
lengthy setup cost. `prepare` then creates the matched restart conditions.
`warm` is the control with the complete evaluation cache and no persisted
Jacobian. `validate` performs one fresh 10-cell tighter replay of the common
endpoint; different endpoints require separate validation. `report` saves only
the compact comparison. Existing completed runs are not overwritten. Worker creation requires
an environment that permits Python process pools. Runtime is machine-dependent;
compare sequential arms on the same host.
