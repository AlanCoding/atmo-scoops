# Coupled replay of the head/displacement subproblem

The conservative [capacity-screen proposal](HEAD_AND_CUTOFF.md) now has a full
periodic replay: **355.8784 days operating-orbit payoff**, compared with
364.9709 days for the corrected-blade source. Dry mass falls by **445.65 tonnes**.
The first compressor trades fewer rows for greater displacement; changed spin
energy, bank length, gas volume and inventory closure are all recalculated.

This is a conditional result inside the existing provisional compressor map.
It does not calibrate low-Re efficiency, stall, bearings or manufactured hardware.
Issue #6 remains open for that evidence. The published v1.0.1 is unchanged.

## What changed and what was held

The source-history subproblem enumerates integer blade-row counts and minimizes
installed bank mass while retaining the complete prescribed throughput demand.
That supplies a candidate, not a claim that the old flow history remains valid.
The new candidate is then compiled and integrated once per input vector.

| Quantity | Corrected-blade source | Restored resized candidate |
|---|---:|---:|
| First-bank rows | 35 | 25 |
| First-bank head capacity, kJ/kg | 940.52 | 689.06 |
| First-bank suction capacity, m³/s | 27,352 | 33,810 |
| Four dive-compressor masses combined, t | 4,235.43 | 3,878.05 |
| First-bank stored rotor energy, GJ | 30.386 | 26.833 |
| Total dry mass, t | 17,983.71 | 17,538.06 |
| New useful liquid per pass, kg | 3,628.11 | 3,628.60 |
| Collection fraction | 99.9739% | 99.9805% |
| Operating-orbit payoff, days | 364.9709 | 355.8784 |

Banks 2–4 retain 45/34/30 rows, with small displacement trims. Perigee, apogee,
diameter, hull length, all five rack inventories/geometries/materials, motor
ratings, solar, battery, propulsion and plant ratings stay fixed. Pump cutoff
remains +600 s. No new efficiency or deployed-hardware benefit is credited.
The same 1,150 s rotor-start lead remains in force. Full-speed envelope capacity
alone was not used to bypass finite spin-up.

Shorter banks enlarge the receiver. The initial reserve estimate therefore scales
inversely with the recalculated main-receiver gas volume, rather than blindly
retaining the old preload. The first replay passes every path screen but leaves
−0.5793 kg and +0.4796 MJ in the reserve closure residuals. That unclosed replay's
355.82-day quotient is not the accepted result.

Two separate forward probes measure derivatives with respect to reserve preload
(+2 kg) and initial gas temperature (+1 K). One external two-state Newton step
then applies **−1.55156 kg and +0.262236 K** relative to the algebraic start.
The normalized 2×2 derivative matrix has condition number 2.21. There is no
iteration inside a cycle, no optimization over material fractions, and no
unbounded search. The correction lies inside a declared 5 kg / 2 K trust region.

The corrected nominal and tighter runs are both feasible. Their payoff difference
is **0.00004282 days**. The tighter run closes reserve species to less than
0.001 kg total; receiver fill is −23.796 Pa against its 50 Pa tolerance.
Mass and energy audit residuals are 2.6e-11 kg and 2.0e-8 MJ. One forward cycle
takes 107 s nominal or 144 s tighter, within the 300 s / 250,000-RHS limits.

This establishes a better feasible candidate, **not a jointly optimized global
solution**. The source-history minimum is a useful subsystem proposal; its
objective and active constraints are different from the full spacecraft's.

## The more aggressive +240 s candidate fails physical screens

The early-cutoff screen proposes 21/26/34/30 rows. Its forward run also completes
normally, in 98 s, and collects 99.9403% of incident air. Nevertheless, it is
not accepted:

- Receiver underfill is −138.51 Pa, outside the 50 Pa band.
- Reserve mass/energy fail periodic closure.
- The larger receiver lowers the corresponding reserve preload and pressure.
  The unchanged feed opening supplies as little as **2.7453 kg/s** against
  **2.8197 kg/s** demand, during approximately −69.36 to −49.23 s.
- This gas-feed shortage loses 223.07 MJ of commanded propulsion electricity
  equivalent and 0.02434% of required thrust impulse. Battery SOC remains above
  63%; this is not an energy shortage or numerical solver failure.

Its 342.99-day quotient is deliberately retained only as a diagnostic, with
`operating_payoff_days=null`. The failed result demonstrates the coupling of
receiver size, perigee/batch, reserve pressure and feed area. It does not prove
that an earlier cutoff is intrinsically bad: the earlier **unchanged-hardware**
+240 s test did not suffer this feed failure. Changing bank sizes also changes
the storage geometry and equilibrium inventory.

## Reproduction and retained evidence

```
.venv/bin/python -m investigations.compressor_map.resized full --output results/transient/compressor_resized/full
.venv/bin/python -m investigations.compressor_map.resized 240 --output results/transient/compressor_resized/240
.venv/bin/python -m investigations.compressor_map.resized full --reserve-delta-kg 2 --output results/transient/compressor_resized/full_mass_probe
.venv/bin/python -m investigations.compressor_map.resized full --temperature-delta-K 1 --output results/transient/compressor_resized/full_temperature_probe
.venv/bin/python -m investigations.compressor_map.restore_resized
```

Run in a clean output tree: completed evidence is protected from overwrite.
`restoration.json` records the exact restored command and the finite-difference
matrix. Repeat that command with `--rtol 2e-9` and a separate output directory
for the tighter check. All six evaluated inputs, outcomes and compact histories
remain in `results/transient/compressor_resized/`; full regenerated histories
are ignored by Git. `resized_evidence.json` identifies the exact primary source
archive and preserves the failed candidate rather than silently discarding it.
