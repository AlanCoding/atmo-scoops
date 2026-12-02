# First-rack leading-edge temperature: preliminary conduction screen

The prescribed-flux work below is historical sensitivity evidence. The new
[first-row convection/inertia diagnostic](../../modeling/metal_coolers/FIRST_ROW.md)
and [9 m constrained length study](../starship_length/README.md) remove the
assumed deposited-energy fraction. They predict the first physical row's mean
temperature; the axial tip-hotspot question remains distinct.

**The completed [axial sensitivity calculation](AXIAL_MODEL.md) extends this analytical screen with conservative heat redistribution, time histories and convergence checks.**

This is offline pre-work for a local thermal constraint, not a new optimized design.
The source is the independently replayed dynamic-shear candidate with a 279.04-day
operating-orbit payoff. It does not revise the published v1.0.1 reference.
Reproduce with `.venv/bin/python investigations/front_rack_tip/screen.py`;
exact inputs and derived values are in [screen.json](screen.json).

## What the saved cycle establishes

| First SiC rack quantity | Value |
|---|---:|
| Solid mass | 376.99 t |
| Bulk peak temperature | 865.06 K |
| Current study temperature cap | 1,000 K |
| Plate thickness / clear spacing | 1.432 / 28.956 mm |
| Rows / physical length per row | 4 / 0.882 m |
| First row's projected cut-edge area | 33.31 m² |
| Broad-face heat-transfer area, all rows | 164,048 m² |

The cycle has one gas temperature and one solid temperature per chamber. Its
peak bulk gas temperature (940.24 K) is already a mixed/cooled inventory state,
not a resolved incoming hot-gas state at the first edge. The saved cycle therefore
cannot establish the actual leading-edge maximum. Adding a small tip node driven
only by that mixed gas would not repair the missing boundary condition.

Using the current conductivity assumption, 40 W/(m K), and the existing SiC heat
capacity at 865 K, 1,165 J/(kg K), gives thermal diffusivity
`alpha = k/(rho cp) = 1.070e-5 m²/s`. The half-thickness diffusion scale is only
0.048 s, but diffusion over the length of one row takes about 20 hours. Neither
scale is an exact equilibration time. They show why a small through-thickness
Biot number cannot justify uniform temperature along the plate.

| Exposure duration | Diffusion length sqrt(alpha t) | Imposed edge flux for a 135 K rise |
|---|---:|---:|
| 60 s | 2.53 cm | 189 kW/m² |
| 120 s | 3.58 cm | 134 kW/m² |
| 180 s | 4.39 cm | 109 kW/m² |

The last column is **a hypothetical conduction sensitivity**, not a predicted
flight heat flux or a bound on actual temperature. It starts a semi-infinite solid
uniformly at 865 K, uses constant properties, applies constant heat flux normal
to its edge, and neglects exchange at the broad faces. It does not combine the
actual timing of the bulk peak with the atmospheric encounter. The analytical
solution of the one-dimensional heat equation is

`Delta T_edge = 2 q_edge sqrt(alpha t)/(k sqrt(pi))`.

The diffusion distance is much shorter than the row length. Broad-face exchange,
nonuniform gas heating, radiation, chemistry and temperature-dependent properties
must be included before this becomes a flight-temperature estimate. In particular,
we cannot assign all 377 tonnes to absorbing a local edge pulse instantaneously.

## What temperature should limit the search?

The code's 1,000 K cap is a study assumption, **not the melting point of SiC**.
The [NIST heat-capacity table](https://webbook.nist.gov/cgi/cbook.cgi?ID=C409212&Table=on&Type=JANAFS)
provides separate alpha-SiC fits below and above 1,000 K. The code currently uses
only the lower interval and clamps its heat-capacity evaluation there. This is
caloric data, not a reusable surface qualification.
[Industrial SiC material information](https://www.ceramtec-industrial.com/en/materials/silicon-carbide)
also distinguishes grades and operating environments; it is not an allowable for
this chemically reacting inlet. Specify a conservative reusable-temperature
limit with its environment and uncertainty, rather than calling an arbitrary
number a universal melting point.

A local model needs an independently justified edge heat input: shock location,
velocity and incidence, gas enthalpy and chemistry, catalytic recombination, and
edge geometry. Whole-craft continuum behavior does not automatically validate a
continuum stagnation correlation at a millimetre-scale edge. Check local Knudsen
number before choosing that correlation. Keep axial conduction explicit and
prevent double counting heat already transferred to the bulk rack.

## Implemented offline score, separate from physical payoff

Let `T_on` be the onset of a preferred thermal margin, and `T_lim` the declared
maximum permitted edge temperature. For `T_on < T_peak < T_lim`, define

`z = (T_peak - T_on)/(T_lim - T_on)`

`J_days = physical_payoff_days + D0 [z/(1-z)]²`.

Below onset the penalty is zero. At or above the limit the candidate is infeasible.
The penalty and its first derivative are continuous at onset; it diverges toward
the limit. With D0 = 1 day, z = 0.5, 0.9 and 0.99 add 1, 81 and 9,801 days.
These are policy examples, not estimated maintenance costs. The [implemented policy and sensitivity sweep](THERMAL_POLICY.md) now test onset, limit and weight. The primary optimizer remains unchanged pending an identified edge boundary.
The solver should handle infeasibility through explicit constraint residuals,
not receive NaNs or an uncontrolled infinite objective during finite differences.
Always report physical payoff, penalty and total score separately.

Diameter stays fixed in the agreed next searches, so shrinking diameter toward
zero is not an available direction. Perigee and length still need physical limits.
A temperature penalty alone does not qualify erosion, oxidation, fatigue or life.
Plate-thickness optimization remains deferred until the thermal boundary model is
credible. No active simulation or optimization equation was changed by this screen.
