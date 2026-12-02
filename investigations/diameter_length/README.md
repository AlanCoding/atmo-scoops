# Diameter, length and solar deployment before a Blender freeze

**Disposition:** no small-diameter candidate from this investigation is accepted.
The [v1.0.2 sizing contract](../../docs/V1_0_2.md) requires complete collection
and a feasible seed before comparing payoffs. The failures below diagnose an
unfinished sizing procedure; they are not permissible design tradeoffs. Proxy
payoff columns have been removed from the human-facing comparison. Raw worksheet
diagnostics remain in the evidence files and must not be used as accepted objectives.

This is a **development worksheet and bounded forward-check investigation**, not a new released spacecraft. The published v1.0.1 assets remain frozen. The fixed downstream coolant system has its own validated development comparison; it has not been jointly resized into these smaller candidates.

## Revised solar motion

At 10 m/s the array first travels one square side with zero generation, then exposes its area linearly over a second side. Folding reverses the same path. The cycle and coast-sizing worksheet share this equation. Warm radiators and deployable rack schedules are unchanged. Acceleration, settling, latching and deployment power are not resolved.

For the historical 1,900 km case: area 2,011,849 m²; equivalent side 1,418.4 m; no generation for 141.84 s after the outbound 200 km gate; full generation after 283.68 s. Deployment and retraction each take 4.73 minutes. Full extension occurs 12.22 minutes after perigee; folding starts 12.22 minutes before the next one. At unchanged area/orbit the integrated solar energy is 90.28% of the old schedule under the same planar eclipse. This is not an updated payoff.

## Existing validated length evidence

The earlier [length continuation](../length_sizing/RESULTS.md) held the 31.7 m outside diameter and included skin friction. L/D 10 → 10.4 gave 278.558 → 277.712 operating-orbit days. Length was an outer continuation parameter, not a continuously optimized coordinate. That historical result predates subsequent compressor refinements and the revised solar schedule; it must not be compared directly to the new worksheet values below.

## New reduced-diameter worksheet

The 9 m outside diameter follows [the Starship diameter reference](https://new.spacex.com/vehicles/starship). This study retains the original bore/outside ratio: 8.517 m inlet bore and 0.241 m radial clearance. That clearance is a geometric scaling assumption, not a qualified shell. It does not assert that a 9 m spacecraft fits inside Starship cargo space.

The numerical basis is the 355.878-day corrected compressor development reference, retained as an explicit sampled fixture with exact inputs, hardware and full-history integrals. Apogee is 2,000 km. Pressure target, material fractions, sheet thickness/gap/row arrangement, Isp and burn duration remain inherited. The 10 m empty mouth, 1 m hatch buffers, 1.5 m head depths, fixed auxiliary mass and actual compressor axial envelopes remain charged.

The reserve retains its fraction of total length for this first sensitivity. Its preload scales with its actual volume, preserving the source initial pressure. This is not an optimized internal partition. The receiver volume is recomputed after all packages, and the atmospheric column is solved for the matching batch at the source storage density. The resulting perigee is an algebraic filling proposal, not a thermal-life result.

First-bank suction capacity scales with inlet area; downstream capacity, rack inventory and process loads initially scale with collected mass. Reboost propellant and electricity are recomputed from the actual orbit, skin drag and finite-burn penalty. Motor ratings also pay for rotor startup, and new arrays pay the clearance travel. Nominal receiver thermodynamic state and processing yield still come from the source, so full cycles must verify them.

| Outside diameter | L/D | Length | Perigee proposal | Dry mass | Receiver gas volume | Side-shear / incident impulse |
|---:|---:|---:|---:|---:|---:|---:|
| 9 m | 10 | 90.0 m | 99.08 km | 437.8 t | 684 m³ | 13.88% |
| 9 m | 12 | 108.0 m | 95.88 km | 518.3 t | 1153 m³ | 11.29% |
| 9 m | 15 | 135.0 m | 92.73 km | 647.0 t | 1909 m³ | 9.59% |
| 31.7 m | 10 | 317.0 m | 85.11 km | 17842.5 t | 84955 m³ | 2.08% |
| 31.7 m | 10.4 | 329.7 m | 84.82 km | 18571.9 t | 89221 m³ | 2.06% |

**These are packing worksheets, not feasible production designs.** The raw records retain rejected arithmetic payoff proxies for diagnosis; they are not ranked here. The forward checks below show why collection and closure must be solved before accepting any dimensions or payoff. Compressor axial length and startup do not scale with batch as a simple volume argument would suggest.

## Startup accounting and bounded numerical checks

The initial pilot used the old apogee-study seed. Its direct-HEOS/BDF runs reached the 250,000-RHS limit near perigee. An adaptive-Jacobian/fixed-composition/table replay completed, but its batch-scaled first motor could not finish accelerating the rotors: modeled compressor flow stayed zero. The partial arithmetic payoffs are rejected. The old pilot inputs and explicit failure records remain for diagnosis.

The corrected worksheet uses the later validated, 1,150 s compressor lead. `spin_power` analytically integrates the existing capped first-order rotor controller and sizes startup electricity to reach 99% rotor speed by 120 s before perigee. This startup allowance is added to scaled compression power and charged to installed motors, peak electrical hardware and energy inventory. It is a declared engineering margin, not a motor-size optimum.

Final `*_startup.replay.json` files report independent bounded forward checks of the corrected 9 m endpoints. The budget remains 300 s / 250,000 RHS calls. No failed closure is replaced by the worksheet yield or an invented payoff. Full histories are local ignored files; inputs, scalar checks and audits are tracked.

## Fixed downstream cooling: implemented scope

The intended architecture is implemented as an optional coupled model: deploy the first SiC rack; keep four downstream Al stores fixed; regenerate those stores with embedded channels, pumps, manifolds, inventory and radiators during coast. [The closed-cycle development case](../fixed_stores/CLOSURE.md) gave 358.259 days versus its matched deployable basis at 355.878 days, a 2.38-day / 0.67% penalty. It retains the old extraction-mechanism mass allowance and does not claim hatch-deletion credit.

The implemented fluid is **pressurized water**, not ammonia (NH₃; ammonium is NH₄⁺). Local coolant reached about 495 K in the filled, pump-off case. [NIST gives ammonia’s critical temperature near 405.4 K](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7664417&Mask=1F), so ammonia cannot remain liquid in that same local state. **That state is not mandatory:** protective circulation can keep the channel region cold while fins store the pulse; controlled emptying or a vapor-receiving accumulator are alternatives. A separate hot circuit is not inherently required. The [clarified design comparison](../../docs/V1_1_FIXED_THERMAL_STORES.md#ammonia-channel-protection-during-collection) distinguishes these choices from the unchanged water calculation.

[Issue #15](https://github.com/AlanCoding/atmo-scoops/issues/15) and [#14](https://github.com/AlanCoding/atmo-scoops/issues/14) remain open for complete integration/qualification. The demonstrated fixed-store loop cannot yet be combined with the newer distributed warm network in one cycle; the adapter explicitly refuses that combination.

## What can be fixed for illustration

9 m outside diameter is the requested scale study, not an accepted flight geometry. Fixed downstream stores with coast plumbing and a deployable front SiC rack are coherent illustration requirements. Length, actual compressor packaging, receiver/reserve split and coolant selection must remain provisional until the small-design cycle satisfies collection, feed and recovery. No blanket hatch-removal mass credit has been applied.

```sh
.venv/bin/python -m investigations.diameter_length.screen
OPENBLAS_NUM_THREADS=1 timeout 300 .venv/bin/python -m investigations.diameter_length.replay d9_ld15_startup
```

`screen.json` contains the complete mass, bank and axial-packing worksheets. `source.json` identifies the retained source fixture. Earlier `pilot`, `adaptive` and historical-seed records are rejected attempts; they are not alternative accepted designs.

## Final small-craft forward checks

Both corrected cases complete one forward integration with adaptive Jacobians, fixed-air coordinates and independently checked HEOS interpolation. No numerical limit was raised. These are forward sizing checks, not constrained optimizations or feasible production cycles.

| Length | Runtime | Captured incident gas | Warm-store overshoot | New liquid in this nonperiodic pass | Accepted repeat-cycle payoff |
|---:|---:|---:|---:|---:|---|
| 90 m | 86.2 s | 41.42% | 72.70 K | 16.57 kg | None |
| 135 m | 89.3 s | 70.54% | 14.80 K | 55.14 kg | None |

Both miss the 99.9% collection target, underfill the receiver and fail periodic inventory/thermal closure. Tiny negative roundoff in a liquid species is not the substantive failure. The geometric worksheet does not determine compressor flow and gas cooling well enough to accept its product estimate. Larger warm storage, stage flow/head allocation, reserve initialization and the perigee/batch match need a bounded joint sizing step.

These failures are not evidence that a 9 m craft cannot work. They establish that freezing a 9 m × 90/135 m drawing from simple scaling would be premature. The 135 m case improves collection substantially, but no interpolation of these nonperiodic cycles supplies a legitimate payoff optimum.

The unchanged historical 1,900 km input with the new solar rule also reached its numerical RHS cap when run through later primary equations; it is not promoted as a new solar-only payoff. The separately integrated solar-availability calculation establishes the 9.72% energy reduction at fixed area without making that claim.

Verification after these changes: **495 tests passed** and all eight cycle/
conservation and Kepler audits passed. The diameter/startup tests check actual
package displacement and the analytic startup rating against an independent
integration of the rotor-energy controller. Passing these tests does not make
the rejected design cycles feasible.
