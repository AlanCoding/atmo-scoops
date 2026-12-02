# Wider length: constrained 9 m family

The wider constrained search selects **540.0 m**, with a **445.48-day operating-orbit payoff**.
Perigee is 82.984 km; apogee remains 2000 km.
Bound hits: L/D.
The length upper bound is still active: no interior optimum was established in the tested range.
The result must be read with the active constraints and the laminar shear
screen below; it is not a structural or reusable-flight qualification.

![Feasible length comparisons](length_comparison.png)

| Length, m | Perigee, km | Payoff, days | Dry mass, t | Admitted | Skin / incident impulse | Bulk SiC peak, K |
|---:|---:|---:|---:|---:|---:|---:|
| 135.0 | 92.924 | 734.97 | 716.35 | 99.92111% | 9.757% | 519.9 |
| 180.0 | 90.404 | 618.67 | 916.54 | 99.95659% | 9.011% | 559.9 |
| 270.0 | 87.374 | 528.15 | 1311.52 | 99.97466% | 8.352% | 614.8 |
| 405.0 | 84.698 | 470.85 | 1862.11 | 99.98374% | 7.957% | 785.5 |
| 540.0 | 82.984 | 445.48 | 2373.20 | 99.98379% | 7.829% | 995.0 |

Intermediate rows are feasible fixed-length/rack continuations, not separately
optimized minima. Only the earlier and final endpoints have constrained
optimizer termination evidence. Infeasible seed arithmetic is excluded.
The earlier endpoint uses the same physical equations; the only primary
package edit in this study widens the geometry validator. Historical hashes
are retained, not relabeled as newly integrated results.

## Why skin friction does not necessarily turn the curve upward

For the implemented laminar finite-plate model, at approximately fixed speed
and transport properties:

```text
skin force ∝ D sqrt(rho L)
captured mass rate ∝ D² rho
skin impulse / captured mass ∝ sqrt(L/rho) / D
```

Increasing length also permits more collected inventory and therefore a
denser atmospheric column. If density rises with usable length, skin impulse
per kilogram approaches a constant; fixed front-equipment overhead can make
it decline toward that limit. Holding perigee fixed would be a different
comparison: added side drag without added supply. The actual impulse ratios
above include the orbit and atmosphere calculation, not just this scaling.

The first compressor retains its installed suction and motor capacity; its
fixed mass is amortized over a larger batch. Later machinery and capacities
scale with batch. Rack inventory remains independently adjustable as a total
with fixed stage fractions. These are inherited grouped sizing assumptions,
not proof that every component is optimally sized.

## Selected variables, active limits and numerical checks

| Coordinate | Selected | Lower | Upper |
|---|---:|---:|---:|
| L/D | 60 | 14 | 60 |
| batch scale | 5.1840279 | 0.8 | 10 |
| rack factor | 0.78439714 | 0.5 | 4 |
| reserve mass factor | 1.0079212 | 0.7 | 1.5 |
| reserve temperature K | 360.84091 | 298 | 400 |

Bulk rack peaks: 994.95 / 549.89 / 500.45 / 444.84 / 362.59 K; retained limits are SiC 1000 K and aluminum 550 K.
The final search uses an inward 0.1 K numerical buffer against material-cap roundoff; independent tighter replay still verifies the original physical limits.
Total rack mass: 40.778 t; first SiC bank: 34.309 t.
Hatch-equipment capacity margin: 25.134%; aft equipment allowance utilization: 75.09%.
Net new liquid: 392.170 kg/pass; incident atmospheric batch: 813.202 kg/pass.
Receiver volume: 9521.01 m³.
SLSQP: `Optimization terminated successfully`; final refinement 3 iterations / 7 new cycles / 626.0 s.
This excludes physical continuation and derivative measurements. Local
measured gradients guide actual full-cycle evaluations; it is a local
constrained solution rather than a global optimum certificate.
The complete investigation retains 57 distinct forward-cycle configurations, including rejected seeds, derivative probes and replay; median recorded evaluation time is 90.9 s. Duplicate summary aliases are excluded. Probe batches ran concurrently; these counts are not a claim of a cheap from-scratch search.
Tighter replay: 121.6 s, payoff change +0.000108 days.
Tight receiver-fill residual: -0.0145977 Pa; reserve mass residual: -0.000491249 kg; reserve energy residual: -0.000413698 MJ.
Species/energy conservation errors: 7.36e-12 kg / 1.41e-09 MJ.
Each candidate is exactly one forward integration. All original physical
and periodic acceptance tests remain; the three equality rescalings only
change numerical conditioning, not their zero sets or acceptance tolerances.

## Interpretation limits

The smooth laminar flat-plate law does not resolve transition, curvature,
reacting flow, lip disturbances or wall heating. Long-hull structural and
stability penalties are also incomplete. Consequently a continued preference
for longer craft under this model is not evidence for unlimited feasible
length. The separate first-row uniform-plate criterion remains omitted;
the prior thickness-grading calculation is an engineering allowance, not
a detailed requalification of every long-craft row.

At selected perigee the skin screen reports Re_L ≈ 3.5e+06, Kn_D ≈ 0.000721, and a reference-state boundary-layer thickness proxy of 20.7 m. That proxy exceeds the 4.5 m hull radius and specifically cautions against treating the planar laminar screen as a validated exterior-flow prediction.

These are development results with deployable coolers. The published v1.0.1
is unchanged; ammonia-cooled fixed stores are not introduced here. Payoff
excludes product export/circularization to a high delivery orbit.

Evidence: [selected inputs and results](guarded_selected.json),
[tighter replay](cycles/final_tight.json), [solver exit](guarded_termination.json),
[bounds and method](guarded_policy.json), [method and scope](README.md).
