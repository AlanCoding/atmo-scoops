# Smaller rows still need a low-Re compressor map

The [contour mass screen](CONTOUR.md) does not make the aerodynamic problem go
away. At each bank's own peak mass flow, the shorter contoured blades have lower
chord Reynolds numbers than the constant-annulus version. An attached smooth
blade-face analogy predicts slightly greater dissipation despite their smaller
metal mass. This is a diagnostic, **not a measured efficiency or rigorous bound**.

The existing saved flow/head map implies a necessary speed of at least
99.778 / 99.773 / 99.996 / 99.998% of nominal at those four peak-flow instants.
This follows by inverting its favorable full-power capacity expression:

```text
q_required / S = speed_fraction − (work / head_capacity)² / speed_fraction³
```

Motor, rack-power and shared-power restrictions can only increase the speed
needed for that flow within this provisional map. This calculation does not
recover a missing recorded rotor-speed history or validate the map. It does
show that assuming a very slow rotor is incompatible with its saved peak flow.

Using that necessary minimum speed, the existing smooth attached-face analogy
is evaluated independently for each rotor and stator row. Actual annulus area
sets axial velocity. Temperature-dependent HEOS density/viscosity set Reynolds
number. Relative rotor speed includes both axial and tangential components.

| Bank | Minimum rotor-chord Re, constant / contoured | Summed attached-face loss, constant / contoured | Saved bank shaft work at this instant |
|---|---:|---:|---:|
| 1 | 655 / 519 | 539 / 579 kJ/kg | 301 kJ/kg |
| 2 | 4,980 / 3,621 | 334 / 364 kJ/kg | 234 kJ/kg |
| 3 | 18,690 / 16,764 | 122 / 131 kJ/kg | 147 kJ/kg |
| 4 | 47,067 / 47,067 | 60 / 60 kJ/kg | Approximately zero |

These striking differences must not be added blindly to the cycle's compressor
power. Its 75% isentropic efficiency already includes a loss allowance. The
attached-face calculation includes neither real cascade turning/separation nor
compressible radial equilibrium, rarefaction, wake interactions or a calibrated
relationship between dissipation and block isentropic efficiency. Adding it in
full would double-count some losses while still leaving others unsupported.

The comparison does establish a model-development priority. The active block
can transfer gas at nearly zero pressure work when the downstream chamber is
below its inlet pressure. Rotating blades still experience drag in that case.
The model currently includes a generic 1% rated-power idle allowance, rather
than an aerodynamic windage/profile-loss law that varies with density, flow and
speed. Bank 4's nominal-speed face analogy is about 2.5 MW at peak flow; its
generic idle allowance is about 0.18 MW. Neither number is a validated loss map.

For banks 1–3, the comparison ratio
`reversible_work / (reversible_work + attached_face_loss)` is approximately
0.280 / 0.325 / 0.456 for the contoured case. Those are **not recommended
replacement efficiencies**. They expose how poorly established a uniform 75%
assumption is at the combination of low Reynolds number and partially loaded
many-row banks. The earlier [module-size study](README.md) evaluated nominal
row head; this study uses actual peak-flow bank work and sums the installed rows.
That distinction explains why these ratios are lower.

A defensible next map must reconcile row geometry, available head, throughflow,
profile/windage loss, speed and motor rating together. The geometric saving is
therefore retained as a conditional proposal; no new payoff is granted here.
The [source-reference dossier](../../modeling/compressor/COMPARABLE_SYSTEMS.md)
and [earlier low-Re comparison](README.md) remain the physical evidence boundary.

Reproduce with `.venv/bin/python -m investigations.compressor_map.contour_aero`.
`contour_aero_results.json` retains every evaluated row and gas state. The input
history is the same immutable named history used by the contour calculation.
