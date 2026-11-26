# Gas resistance of the fixed-cooler face manifolds

The counted face grids and return bends have a small gas-drag power penalty
in the closed faster-loop case: **0.230 MJ/orbit**, versus **8,171 MJ/orbit** of
ordinary compression and **1,495 MJ/orbit** of the existing plate surcharge.
This is a prescribed-history screen, not validation of the complete plumbing
or permission to ignore its pressure losses in a different geometry.

## Geometry and equation

Each of four sheet rows has a feed and return face. Their projected obstruction
must be summed over **eight serial faces**; it is not one large blockage at a
single station. The calculation uses the largest counted grid diameter and
face blockage on every row, plus each U-bend's projected bounding rectangle.
It does not use the curved tube's entire wetted area as frontal area. Local
velocity is estimated from the common bore area minus that face's obstruction.

```text
U = mdot / [rho A (1 − face_blockage)]
Re_D = rho U D / mu
Cd_screen = 1 + 10 / Re_D^(2/3)
delta_p = sum[Cd_screen × projected_area / A] × rho U²/2
electric power = delta_p × (mdot/rho) / (eta_compressor eta_motor)
```

This is the repository's provisional isolated-cylinder expression, not a newly
fitted array law. The independent-cylinder no-slip values in
[Li, Peng and Kouser, Table 1](https://arxiv.org/abs/2205.15886) are 2.0057,
1.5016 and 1.3389 at Re 20, 40 and 100. The screen exceeds those values by
17.5%, 23.5% and 9.4%. Their work also demonstrates that slip changes cylinder
drag; no slip benefit is credited here. The paper's slip-length parameter is
not automatically a measured molecular accommodation coefficient for our gas.

[Tritton's original experiment](https://doi.org/10.1017/S0022112059000829)
measures circular-cylinder drag over Re 0.5–100. It establishes the relevance
of low-Re cylinder data, not the correctness of summing drag through our
closely spaced, plate-adjacent manifolds. The accessible later study supplies
the numerical benchmark used above; the original experiment's full data table
was not available in this run.

## Closed-cycle state used for the screen

| Rack | Largest face pipe diameter | Face blockage including bends | Face-pipe Re at peak withdrawal | Pressure drop at peak withdrawal | Drop / chamber pressure | Added electricity per orbit |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 10.97 mm | 2.22% | 27.31 | 0.1063 Pa | 0.01251% | 0.2130 MJ |
| 3 | 8.47 mm | 1.76% | 22.30 | 0.02538 Pa | 0.000918% | 0.01433 MJ |
| 4 | 7.76 mm | 1.62% | 21.11 | 0.00975 Pa | 0.000151% | 0.00214 MJ |
| 5 | 9.04 mm | 1.86% | 1.81 | 0.00222 Pa | 0.000677% | 0.00084 MJ |

Racks 2–4 use their actual outlet-compressor flows. Rack 5 uses **coast plant
withdrawal**, not the roughly 41 kg/s arriving at the receiver during collection.
The current receiver is well mixed, with an outlet rack; it does not require
all incoming gas to cross that rack immediately. Changing that flow layout
requires a different model. Peak combined extra power is about **0.96 kW**.
Tripling this entire screen gives 0.691 MJ, still only 0.00846% of ordinary
compression electricity. Those factors are sensitivity assumptions, not a
statistical interval or a rigorous upper bound.

## Limits and a packaging finding

The smaller 2 mm U-bends operate below the face pipes' Reynolds number. The
combined Re≥1, Re≤180, Kn≤0.01 screen is exceeded for some obstacle during
33.1%, 6.88%, 6.40% and 100% of transported mass in racks 2–5 respectively.
For rack 5 it is mainly the small bend Reynolds number, not a large absolute
pressure drop. Those portions remain flagged, not silently validated by a
small energy total. The independent, homogeneous-velocity sum omits plate
interaction, wakes, joints and additional skin friction along axial tubes.
No additional gas heat-transfer benefit is credited to the coolant plumbing.

The **perimeter trunks** are a separate packaging problem: their maximum
diameters are about **75, 58, 53 and 58 mm**, whereas the row service clearances
are only **44, 41, 43 and 45 mm**. They cannot occupy the same clearance geometry
as two small face-grid pipes. Two radially separated annular tracks outside the
gas bore are a possible arrangement within the outer shell, but their longer
routes, stubs, penetrations and collisions have not been resolved. Alternatively,
larger axial clearances must be paid for. The existing algebraic volume debit
does not establish either arrangement. This screen therefore **excludes trunk
intrusion into the gas path** rather than pretending that the full manifold
system is qualified. This limitation remains in issues #12 and #15.

An [analytic two-track packing calculation](trunk_packing_results.json) now
places all eight rings per rack on separate supply/return radii. Ring-to-ring
surface clearance is **7.0–7.9 mm**, including neighboring rows. Required outer
radii are **15.162, 15.128, 15.118 and 13.125 m**, inside the 15.85 m craft radius.
The longer circumferences add about **35 kg of metal and 0.0368 m³ of water**
when every ring is conservatively given its bank's maximum diameter. These are
only route increments, not a complete added-hardware mass estimate.

![Local section of two radially separated perimeter tracks](trunk_packing.png)

The ring envelopes extend **16–27 mm beyond each end** of the existing axial
row allocation. The same-radius arrangement has actual overlapping rings;
the two-track arrangement resolves that ring collision, but not stubs through
pressure walls, axial-end conflicts or the receiver's shared equipment space.
The proposal is not yet applied to gas volume or payoff. Reproduce the analytic
clearance and illustration with `investigations.fixed_stores.trunk_packing`
and `investigations.fixed_stores.trunk_plot` respectively.

## Coupled implementation boundary

The optional `manifold_loss_multiplier` adds the counted obstacles to the
existing **compressor-electricity surcharge** path. Its power is paid through
the same motor/bus limits and deposited into the existing thermal ledger.
The base case is exactly zero. No pressure support, capture or heat-transfer
improvement is assigned to the added pipes. The actual hydraulic pump/rack
intersection explicitly refuses this geometry until a compatible obstacle-flow
relation exists; it cannot silently discard the new resistance.

The isolated source curves, geometry, equation and outputs are in
[manifold_gas_input.json](manifold_gas_input.json), its compact NPZ, and
[manifold_gas_results.json](manifold_gas_results.json). Run:

```sh
.venv/bin/python -m investigations.fixed_stores.manifold_gas
.venv/bin/python -m investigations.fixed_stores.manifold_replay --multiplier 0 --output results/transient/fixed_stores/manifold/m0
.venv/bin/python -m investigations.fixed_stores.manifold_replay --multiplier 1 --output results/transient/fixed_stores/manifold/m1
```

Named completed outputs refuse overwrite. Coupled results are evaluated
separately from the prescribed-history arithmetic above.

## Coupled result

| Manifold surcharge | Added electricity | Conditional production payoff | Cycle equations |
|---|---:|---:|---|
| Disabled | 0 | 358.259330 days | Pass; original result exactly reproduced |
| 1× screen | 0.230290 MJ | 358.259329 days | Pass |
| 3× screen | 0.690869 MJ | 358.259323 days | Pass |
| 3×, tighter integration | 0.690869 MJ | 358.259382 days | Pass |

The apparent few-millionths-of-a-day improvement is **not a physical payoff
credit**: it is smaller than the 0.000059-day nominal/refined difference.
The conclusion is that this particular additional penalty is economically
negligible at the resolved precision. Installed mass, initial state, capture
requirement and orbit are held fixed; no closure coordinates are readjusted.
All runs retain approximately 99.98096% capture and pass the reserve, energy,
thermal and pressure constraints. The largest audit residuals are below
6e−11 kg species and 2e−8 MJ energy.

Runs finish in 248–291 seconds and at most 230,087 RHS evaluations, below the
unchanged 300-second/250,000-evaluation caps. Their exact runtime source, inputs,
refinement, source curves and local ring-clearance results are frozen in the
[evidence manifest](manifold_evidence.json). The primary model refuses the
obstacle geometry in its actual pressure/flow solver; only the declared
power-cost comparison has been implemented. Remaining flow-domain and package
limitations above therefore remain relevant despite successful cycle closure.

```sh
.venv/bin/python -m investigations.fixed_stores.manifold_replay --multiplier 3 --output results/transient/fixed_stores/manifold/m3
.venv/bin/python -m investigations.fixed_stores.manifold_replay --multiplier 3 --rtol 5e-9 --output results/transient/fixed_stores/manifold/m3_tight
.venv/bin/python -m investigations.fixed_stores.manifold_evidence
```
