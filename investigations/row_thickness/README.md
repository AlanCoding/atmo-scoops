# Thickness grading within the first SiC bank

See the [selected comparison and its actual thickness correction](RESULTS.md).

This separates a scalar component calculation from a conditional full-cycle
comparison. It does not implement differently sized rows in the primary model.
The starting reference is the [9 m constrained length design](../starship_length/RESULTS.md).
Its four identical SiC rows already satisfy the first-row cap (953.8 K).

The question is whether row thickness can be redistributed so that the separate
uniform-row constraint need not drive total spacecraft rack inventory. The
calculation conserves metal mass and exposed area when redistributing thickness;
it does not create free heat capacity or send the full incident heat to every row.

## Scalar calculation

`calculate.py` takes the saved admitted-flow, pressure and atmospheric enthalpy
histories. Four serial gas/solid heat exchangers use the same finite-flow
convection/accommodation approximation as the independent row diagnostic, with
temperature-dependent SiC heat capacity. An HP-equilibrium gas table supplies
temperature, frozen-composition cp and gas constant as enthalpy falls. Gas leaving
one row is the next row's inlet. Each solid row has its own thermal inertia.
This is a quasi-steady gas path with transient solids, not an inlet-flow solution.

The reference SiC plates are 1.4318 mm thick, with 30.3876 mm center pitch and
28.9558 mm clear gap. Plate positions, row lengths and frontal area stay fixed
within each comparison. Thickening a plate narrows its gas channel; it does not
quietly expand the hull. Moving thickness between rows preserves the sum of
solid volumes, gas volumes and wetted areas.

To expose the engineering trade, the aggressive scalar example uses the older
mass-scaled source inventory: shorten the first bank by the selected reference's
3.3878 rack multiplier, while imposing the same incoming batch. This is an
**offline counterfactual**, not a feasible whole spacecraft. The bank contains
8.151 t SiC rather than the current 27.613 t, with four 0.2365 m physical rows.
The primary-cycle checks subsequently show that such a large reduction cannot
be accepted merely because the metal survives: complete collection also matters.

| Aggressive scalar example | Thicknesses, mm | Peak temperatures, K | SiC mass, t |
|---|---|---|---:|
| Uniform | 1.432 / 1.432 / 1.432 / 1.432 | 1922 / 688 / 325 / 301 | 8.151 |
| Add metal to first row to reach cap | 4.014 / 1.432 / 1.432 / 1.432 | 1000 / 583 / 318 / 301 | 11.826 |
| Redistribute existing metal | 4.808 / 0.519 / 0.200 / 0.200 | 904 / 904 / 491 / 347 | 8.151 |

The last two rows retain the existing 0.2 mm thickness floor, so the final
temperatures are not all equal. Exact equalization is unnecessary to satisfy
the cap. The first two hot rows are balanced; the cooler rows retain their
manufacturing allowance. The equivalent blended temperature is about 873 K,
so a whole-bank average is not automatically the maximum local temperature.

The thick first row's fully exposed cooldown to its starting temperature takes
about 2673 s (44.5 minutes), using the existing emissivity 0.8, view factor 0.7
and absorbed load 80 W/m². The saved cycle leaves about 74 minutes between front
bank release and the cycle boundary, before small motion allowances. Maximum
through-thickness Bi is below 0.001. This supports accessible thermal capacity
and coast recovery under the current assumptions; it does not resolve the axial
leading-edge tip or support stresses. Halving the scalar time step changes the
graded example's peak temperatures by less than 0.014 K.

## Resistance: the distinction that matters

At a fixed local gas state and mass flow, laminar parallel-channel friction is

```
gap = pitch - thickness
open_fraction = gap / pitch
velocity = mass_flow / (density * frontal_area * open_fraction)
pressure_drop = 12 * viscosity * row_length * velocity / gap²
```

Thus, at fixed center pitch, each row's viscous drop scales as `gap^-3`,
including the change in open-area velocity. For equal row lengths and a common
gas state, the bank ratio is the average of `(original_gap / row_gap)^3`.
The 4.014 mm first-row-only addition raises that row's resistance 32.3%, but
the entire bank's resistance 8.09%. The mass-conserving graded example raises
the common-state bank resistance 3.17%, despite its first row rising 45.1%.

For a small first-row increment delta, taken equally from the other three rows,

```
bank_ratio = [(1 - delta/gap)^-3 + 3(1 + delta/(3 gap))^-3] / 4
           ≈ 1 + 2(delta/gap)²
```

The first-order change cancels under this common-state approximation. This is
why a small thickness redistribution can be hydraulically inexpensive.

**Common-state geometry is not the full hot-gas penalty.** A second diagnostic
integrates local-state viscous work along the exponential enthalpy profile of
each row's epsilon-NTU approximation. It uses 12-point spatial quadrature; an
arithmetic inlet/outlet mean would over-weight the short hot inlet region.
In the aggressive example, ideal viscous work rises from approximately 899 to
1154 MJ, about 28%. Peak nominal drops are approximately 122 and 170 Pa.
These absolute drops are too large relative to the saved inlet pressure for a
small-drop, fixed-pressure channel calculation to establish achievable flow.
The power-only primary model has the same general applicability limitation.
These figures identify an inlet/pressure-profile modeling need; they are not
validated hardware power ratings or an applied payoff correction. Restart and
leading-edge shape losses are also not recalibrated by this scalar comparison.

## Conditional full-cycle comparison

The separate `bulk_search` keeps all primary material limits, 99.9% admission,
receiver fill, reserve feed, impulse, periodic thermal/electrical recovery,
volume and conservation requirements. It removes only the extra uniform-first-
row temperature cap and preference penalty. Diameter remains 9 m and length is
free within the existing local L/D 14–15 range; the stage rack mass fractions
remain fixed. The primary geometry still has uniform plates. Any acceptance of
thickness grading is therefore an engineering allowance, checked offline on the
selected cycle, rather than a quietly integrated new pressure-loss model.

The broad initial search was interrupted after a secant update from a strongly
infeasible low-rack case produced poor closure directions. Its completed trials
are retained. Controlled mass probes then locate the complete-collection boundary;
fresh perturbations there supply the local SLSQP derivatives. A response measured
just outside the collection boundary gave a misleading rack-mass direction even
after a successful solver exit; a nearby feasible design was cheaper. The final
search therefore refreshes inside the feasible region and uses the measured
nonlinear rack response as a correction to its local derivative model. Actual
full-cycle values, not surrogate values, determine acceptance. Each
candidate remains one forward cycle, with a 300 s / 250,000-RHS limit. Physical
failure is never accepted as a favorable arithmetic payoff.

## Reproduction

From the repository root, using the local venv:

```sh
# On a fresh checkout, reconstruct the earlier scalar source trajectory:
.venv/bin/python -m investigations.row_thickness.replay_source
.venv/bin/python -m investigations.row_thickness.calculate
.venv/bin/python -m investigations.row_thickness.finish probe --index 0 --base bracket_3.04 --prefix inside_probe --step-scale .5
# Repeat probe indices 1 through 4.
.venv/bin/python -m investigations.row_thickness.finish optimize --base bracket_3.04 --prefix inside_probe --step-scale .5 --label refined --response-curve
.venv/bin/python -m investigations.row_thickness.finish tight
.venv/bin/python -m investigations.row_thickness.candidate
.venv/bin/python -m investigations.row_thickness.report
```

`results.json` retains scalar geometry, temperatures, absorbed heat, cooldown and
hydraulic diagnostics. `bulk_search` retains exact cycle inputs and scalar
acceptance evidence. Full trajectories are local ignored artifacts. The scalar
reference uses `.local-artifacts/starship_length/tight.json.gz`, reproducible
from the previous study's exact saved inputs and tight-replay command.
