# A repeatable fixed-cooler cycle with an external reserve correction

The faster, fixed downstream coolers now satisfy the model's complete cycle
constraints at **358.2593 days** of dry mass per new liquid production rate.
This is a **conditional development calculation**, not a qualified v1.1 release
or a circular-apogee delivered payoff. The published v1.0.1 remains unchanged.

The [five carried passes](CARRIED.md) established thermal recovery but left a
reserve inventory drift. Three forward probes of that same hardware, followed
by one external Newton correction, remove the drift. Each simulation integrates
one cycle only; there is no hidden iteration or thermal reset inside a candidate.

## What was changed

The initial state is the terminal state after the fifth carried pass, with only
new liquid offloaded. All 40 base states and 36 added solid/coolant coordinates
are preserved, except for the two explicitly corrected reserve coordinates:
total gas mass and gas temperature. Species fractions remain unchanged and
reserve internal energy is recalculated using the existing gas calorics.

The receiver target is a matching datum, distinct from its pressure rating.
For this equal-orbit comparison it is set to the fifth cooled pass's achieved
**4,944.544 Pa**, instead of the old **5,117.952 Pa** warm-design target.
Perigee remains **84.99924 km**, apogee **2,000 km**, and the receiver rating
**7,992.968 Pa**. Lowering perigee to recover an old pressure would add gas and
heat, changing the question. The ±50 Pa target tolerance, 99.9% capture floor,
and every pressure, feed and thermal path constraint remain enforced.

The measured Jacobian relates reserve mass/temperature changes to end-minus-start
reserve mass and internal energy:

```text
                     initial mass (kg)    initial temperature (K)
mass drift (kg)          −0.483567             −0.697847
energy drift (MJ)         0.0047614            −1.828108
```

It comes from the base case, a +2 kg probe and a +1 K probe. With declared
coordinate scales of 2 kg/1 K and residual scales of 0.1 kg/1 MJ, its condition
number is **8.08**. The correction is **+2.73755 kg, −0.074242 K**, within the
declared 5 kg/2 K trust region. Initial reserve becomes **3,042.304 kg at
341.2519 K**. This is a small state correction, not new storage or feed hardware.

## Result and refinement

| Quantity | Restored | Tighter integration |
|---|---:|---:|
| Integrator relative tolerance | 1e−8 | 5e−9 |
| Dry mass | 17,655.429 t | Same hardware |
| New liquid per orbit | 3,628.605471 kg | 3,628.604930 kg |
| Conditional production payoff | 358.259330 days | 358.259384 days |
| Incident gas captured | 99.98096% | 99.98096% |
| Reserve mass drift | +0.000284 kg | +0.000747 kg |
| Reserve energy drift | +0.000013 MJ | −0.000247 MJ |
| Largest added thermal closure norm (limit 1) | 0.004465 | 0.004466 |
| Receiver target mismatch | +2.476 Pa | +2.476 Pa |
| Minimum supplied reserve margin | 47.172 kg | 47.172 kg |
| Peak local coolant temperature | 495.102 K | 495.102 K |
| Conservative local boiling margin | 36.101 K | 36.101 K |
| Runtime / RHS evaluations | 255 s / 213,258 | 276 s / 228,826 |

Both runs pass all equation constraints, conserve species to below 6e−11 kg
and energy to below 1e−8 MJ, and stay below the existing 300 s/250,000-evaluation
caps. The greatest spatial metal start/end temperature difference is about
0.00115 K; the greatest local-fluid difference is 0.000447 K. The terminal
thermal state is not being forced back to its initial value.

Compared with the **355.8783-day**, **17,538.060 t** direct-deployment development
basis, the fixed-loop case adds about **117.37 t** and **2.38 days (0.67%)**.
This comparison retains the old extraction-mechanism allowance, so it gives
no unearned hatch-removal mass credit. It also retains the same effective
gas-side thermal-spacing and compressor assumptions. Coolant manifolds can
obstruct gas and their gas-side loss is still unqualified; joints, penetrations,
fatigue and detailed radiator deployment also remain open. These limitations
prevent declaring a new release despite successful numerical closure.

## Reproduction

The [immutable evidence manifest](closure_evidence.json) records the five named
probe/refinement inputs, outputs, correction and exact source archive. Full
cycle histories remain ignored runtime artifacts. The source archive is needed
to reproduce this checkpoint after further component changes.

```sh
.venv/bin/python -m investigations.fixed_stores.closure_probe --output results/transient/fixed_stores/closure/base
.venv/bin/python -m investigations.fixed_stores.closure_probe --mass 2 --output results/transient/fixed_stores/closure/mass
.venv/bin/python -m investigations.fixed_stores.closure_probe --temperature 1 --output results/transient/fixed_stores/closure/temperature
.venv/bin/python -m investigations.fixed_stores.closure_correction
.venv/bin/python -m investigations.fixed_stores.closure_probe --mass 2.7375521747491733 --temperature -0.07424193117053818 --output results/transient/fixed_stores/closure/restored
.venv/bin/python -m investigations.fixed_stores.closure_probe --mass 2.7375521747491733 --temperature -0.07424193117053818 --rtol 5e-9 --output results/transient/fixed_stores/closure/restored_tight
.venv/bin/python -m investigations.fixed_stores.closure_evidence
```

Completed paths refuse overwrite. Restore into a clean reproduction workspace
or use fresh output paths and update the analysis inputs deliberately.

## Exact hydraulic reuse

The subsequent [memoization replay](cache_evidence.json) repeats the restored
input with a bounded, per-network cache of hydraulic results keyed by exact
rack/local-temperature/remote-temperature values. It performs no rounding or
property approximation. Recompiling hardware clears the cache; entries are
immutable and cannot leak between candidates. The 512-entry limit bounds memory.

Every saved state, closure residual, conservation result, payoff and RHS count
is **bit-for-bit identical** to the uncached restored run. Runtime changes from
255.4 to 247.4 seconds in these individual runs; that modest difference is not
a statistical speed benchmark. The purpose is to eliminate redundant property
work safely, not to loosen numerical tolerances or increase the run budget.
