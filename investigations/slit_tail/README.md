# Adaptive Jacobians for the dilute-flow tail

This investigation separates a numerical failure from a physical failure. It
changes how the stiff integrator estimates derivatives, not the slit resistance,
gas properties, compressor map, controls or closure tolerances.

## Reproducer and cause

An actual forward trajectory was stopped at +220 s, preserving every state and
ledger. Four methods then attempted the same ten-second interval, with a
30-second/30,000-RHS limit each:

| Local method | Outcome |
|---|---|
| Fixed relative Jacobian step 1e-6 | 30-second limit |
| Fixed relative Jacobian step 1e-4 | 30-second limit |
| Tighter hydraulic root with fixed Jacobian | 30-second limit |
| SciPy's roundoff-adaptive Jacobian | Completed in 10.5 s |

The state was dilute, with chamber pressures 2.78, 0.93, 5.72, 160 and 4,481 Pa;
gas temperatures were 817, 465, 428, 392 and 340 K. The failure was not a crossing
of a 2,000 K property-table boundary. The saved prefix is a diagnostic snapshot,
not a candidate payoff or a replacement initial condition for a whole cycle.

Using the adaptive method over the **whole** cycle exposed a second problem:
finite-difference factors grew on inactive coordinates until they overflowed in
the near-vacuum prefix. Dense reconstruction then propagated `0 * inf` into NaNs.
The failure occurred before the pressure-tail problem. These are distinct
numerical mechanisms.

## Bounded adaptation

The explicit `BDF_adaptive` option reuses the installed SciPy implementation's
roundoff-aware step choice. Between Jacobian calls it bounds factors to
`[1000 epsilon, 1e-4]`; SciPy can make one internal 10-fold retry. The physical
perturbation is this factor times `max(atol, abs(state))`, with the usual
representable-step correction. These are derivative probes, not state changes.

Passive accounting ledgers never feed the vector field. Their Jacobian columns
are exactly zero, so their perturbations reuse the unperturbed derivative rather
than calling the physical model. Physical coordinates retain adaptive probes,
including coordinates that can later become active. Factors restart at each
existing hybrid event; physical states and ledgers do not restart.

The original `BDF` and `BDF_auto` methods remain available. The new option uses
SciPy's private `num_jac` helper, tested here with SciPy 1.18.1; a dependency
upgrade must rerun the derivative and stiff-system tests. The implementation
being reused is [SciPy's IVP common module](https://github.com/scipy/scipy/blob/v1.18.1/scipy/integrate/_ivp/common.py).

## Whole-cycle comparison

All runs use the corrected compressor-blade hardware, fixed-air coordinates,
one forward integration, and the existing 300-second/250,000-RHS limits. No
failed calculation is assigned a feasible payoff. Exact outcomes, including
any tighter run that exceeds its budget, are in [results.json](results.json).

The power-only 1e-8 and 2e-9 runs complete in 115.0 and 154.5 seconds, respectively;
their payoff difference is 0.0000416 day. The nominal pressure run completes in
272.4 seconds. **Pressure runs at 2e-9 and 5e-9 both reach the 300-second limit**,
without the inactive-column overflow. They are retained as unresolved trials.
Thus this fix establishes finite derivative probes and a completed nominal
pressure trajectory; it does not establish a tighter-replay-qualified pressure
checkpoint or make that branch suitable for an expensive search yet.

The nominal power-surcharge case returns to the feasible reference near 364.971
days. The nominal pressure-coupled case completes, but captures only 89.80% of
the available air and ends about 312.8 kg below its initial propellant reserve.
Its receiver also underfills. Its 411.53-day arithmetic quotient is therefore
**not a repeatable payoff**. The same hardware was used in both cases; it was
not resized or optimized for the pressure-coupled law.

At peak flow the first rack loses about 15% of inlet pressure; later racks lose
far less. About 6.45% of the first-rack processed mass lies outside the declared
continuum screening domain. Completing this integration does not validate the
tail's rarefied resistance, thermal equivalent spacing or compressor map.
The physical question remains in issue #5, separately from the Jacobian fix.

The subsequent [HEOS-table replay](TABLE_REPLAY.md) completes both 1e−8 and
2e−9 pressure integrations within the same budget. It preserves the 89.8%
capture deficit and tests a separately resized first bank. The earlier direct-
property timeouts above remain valid historical outcomes; this new result uses
an explicitly selected, independently checked interpolation mode.

## Reproduction

```
.venv/bin/python -m investigations.fixed_composition.run power_only --integrator BDF_adaptive --output-root results/transient/slit_tail/bounded
.venv/bin/python -m investigations.fixed_composition.run pressure --integrator BDF_adaptive --output-root results/transient/slit_tail/bounded
.venv/bin/python -m investigations.fixed_composition.run power_only --integrator BDF_adaptive --rtol 2e-9 --output-root results/transient/slit_tail/bounded
.venv/bin/python -m investigations.fixed_composition.run pressure --integrator BDF_adaptive --rtol 2e-9 --output-root results/transient/slit_tail/bounded
.venv/bin/python -m investigations.fixed_composition.run pressure --integrator BDF_adaptive --rtol 5e-9 --output-root results/transient/slit_tail/bounded
```

Completed output folders are immutable. Select a new output root for another
trial. The evidence manifest freezes the primary source and compact outputs;
large disposable cycle histories remain ignored. The earlier local reproducer
uses the source archived under `investigations/fixed_composition`, as recorded
by its equation hash. It is not silently represented as a run of the later fix.
