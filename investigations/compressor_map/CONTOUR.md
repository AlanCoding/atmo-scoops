# Compressor area should follow density through the bank

The constant-annulus mass model can overstate downstream blade size. On the
saved **355.878-day development trajectory**, a row-by-row flow-area envelope
reduces estimated dive-compressor mass from **3,878 t to 2,701 t**, while retaining
the original motor and accessory allocations. This is a **1,177 t geometric
mass opportunity**, not an accepted new spacecraft or payoff.

The same proportional accessory factor used by the existing compiler would
instead give 2,348 t, a 1,530 t reduction. That extra saving is not the conservative
proposal: shorter blades do not establish lighter bearings, seals or supports.
The unchanged allocations are retained in the 2,701 t figure.

## A bank has many rows, each seeing denser gas

The four cooled banks contain 25 / 45 / 34 / 30 aerodynamic rotor rows in this
development case. Their many parallel 0.5 m modules remain separate from those
serial rows. Each module keeps its outer diameter, shaft speed and row count.
Its hub can grow downstream as the required annulus becomes smaller.

For each saved instant and each fractional position through a bank, the screen
calculates temperature-dependent gas enthalpy, the reversible reference endpoint,
pressure, density and volume flow. It distributes the actual bank shaft work
equally among its existing rows and uses the parent's 75% cumulative isentropic
efficiency assumption. This interpolation describes possible intermediate
states; it does not demonstrate a row map or a particular velocity triangle.
There is no hidden cooling within a bank.

At row j the installed-area ratio is

```text
A_j / A_0 = max_t [m_dot(t) / rho_j(t)] / max_t [m_dot(t) / rho_0(t)]
```

The original inlet area A_0 is retained. Thus its existing margin over actual
peak suction flow—1.157 / 1.028 / 1.014 / 1.000 for the four banks—is retained
throughout each bank. Every saved point contributes to the maximum, including
startup and dilute tails. This is more restrictive than sizing downstream rows
from one favorable peak collection instant.

The result is not always a narrowing passage. Bank 4's largest volume flow
occurs during a nearly zero-head transfer, around +67 s, so **all its rows still
need essentially the original area**. Bank 3 also stops narrowing partway through
the bank because a different low-head part of the history becomes controlling.
Storage pressure alone cannot determine compressor contour independently of
its operating schedule.

## Conditional geometry and mass

| Bank | Outlet area / inlet area | Original mass | Contoured, original accessories retained | Original / contoured length | Original / contoured rotor energy |
|---|---:|---:|---:|---:|---:|
| 1 | 54.68% | 2,712.06 t | 1,889.87 t | 3.656 / 2.478 m | 26.833 / 18.719 GJ |
| 2 | 45.63% | 893.26 t | 582.96 t | 6.576 / 4.052 m | 8.837 / 5.728 GJ |
| 3 | 74.91% | 193.64 t | 149.10 t | 4.967 / 3.774 m | 1.854 / 1.429 GJ |
| 4 | 100.00% | 79.08 t | 79.08 t | 4.373 / 4.373 m | 0.653 / 0.653 GJ |

Blade count changes to retain the same tip solidity as blade height/chord shrink.
Disks grow in radius and their centrifugal stress is recalculated; they are not
simply reduced in proportion to gas area. The largest disk self-stress screen is
312 MPa, within the existing assumed 400 MPa allowable. Minimum blade height is
48 mm and minimum axial chord 24 mm. Material temperature, fatigue and stress
concentrations are still unqualified, as in the source hardware model.

The structural method retains the existing per-blade volume factor, casing
gauge, disk formula and aspect-ratio assumptions. Their origin and limitations
are in [the comparable-system dossier](../../modeling/compressor/COMPARABLE_SYSTEMS.md).
[NASA/CR-2010-216794/VOL2, pp.135–136](https://ntrs.nasa.gov/api/citations/20100042398/downloads/20100042398.pdf)
supports treating passage geometry, aspect ratio, solidity and row count
separately. It does not validate our low-Re blade shapes or assign them an
ordinary engine efficiency. The screen is not a full implementation of WATE.

![One-module casing and hub envelopes for the four banks](contour.png)

## Thermodynamic and numerical checks

The rapid path uses HEOS mixture enthalpy/entropy as functions of temperature at
1 kPa, with the dilute-gas pressure entropy term. Full HEOS checks at actual
pressures give maximum density error below **0.0025%**, temperature error below
**0.0067 K**, and final pressure disagreement with the saved cycle below
**0.0026%**. These small property errors do not calibrate the much larger
aerodynamic uncertainty. Static/total kinetic-energy corrections, turning,
radial equilibrium, tip clearance and off-design matching are not resolved.

An all-ones area profile reproduces the existing bank's mass and rotor energy.
The new calculation preserves module count and common shaft speed. A synthetic
high-flow/low-head case verifies that it can set the downstream area even when
another instant sets the inlet area. The saved report records excluded negligible
flows and thermodynamic discrepancies rather than hiding them.

## What would be needed to credit the saving

Changed rotor inertia affects startup electricity and speed history. Shorter
banks change receiver volume, passive reserve transfer and pressure matching.
The resulting trajectory must stay inside each installed row's area/head envelope;
the original history cannot be assumed unchanged. A coupled replay must count
those effects and restore all cycle states before reporting any conditional
payoff. A physical release additionally needs the low-Re maps and structural
evidence already identified in issue #6.

The smaller local chords also require another blade Reynolds-number assessment.
Higher density helps, shorter chord hurts, and neither effect may be inferred
from the first-bank inlet alone. The [row-loss follow-up](CONTOUR_AERODYNAMICS.md)
finds lower chord Re and slightly greater attached-face dissipation in the
contoured rows; its analogy is not a calibrated efficiency map. No reduction in motor rating, solar, batteries,
coast machinery or component uncertainty is credited in this screen.

```sh
.venv/bin/python -m investigations.compressor_map.contour
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.compressor_map.contour_plot
.venv/bin/python -m pytest -q tests/test_compressor_contour.py
```

The named `contour_input.json` and `contour_input.npz` retain the needed saved
states and hardware, so this component calculation does not require regenerating
an ignored full-cycle file. `contour_results.json` reports every row's geometry
and binding time. The published v1.0.1 remains unchanged.
