# Is laminar exterior friction justified?

**Not as an established flow regime.** The Reynolds numbers do not justify
silently treating this Mach-28 hull as laminar. Conversely, they do not
establish fully turbulent flow everywhere either. Transition depends on
disturbances, wall conditions and the actual exterior shock/boundary layer.

The compressibility-corrected comparison still selects the longest allowed
craft: **540.0 m**, diameter 9 m, **448.47 days** operating-orbit payoff.
Perigee is **82.9756 km**, apogee 2,000 km.
This is **+2.99 days** versus the laminar constrained result.
**No interior length optimum was found within 135–540 m.** This is a local
constrained comparison, not proof of unlimited length or a globally
optimal design. The physical skin model remains unqualified.

![Skin friction and length sensitivity](comparison.png)

## Reynolds numbers at perigee

These use freestream/edge density and viscosity, with Re_L=rho U L/mu.
Re_D is provided for scale; it is not a replacement flat-plate transition criterion.

| Length, m | Perigee, km | Re_L | Re_D | Mach |
|---:|---:|---:|---:|---:|
| 135 | 92.924 | 151,202 | 10,080 | 27.69 |
| 180 | 90.404 | 308,490 | 15,425 | 27.78 |
| 270 | 87.374 | 795,460 | 26,515 | 28.05 |
| 405 | 84.698 | 1,935,344 | 43,008 | 28.26 |
| 540 | 82.984 | 3,497,447 | 58,291 | 28.33 |

These are the saved feasible comparison geometries; the corrected solver
slightly adjusts perigee and inventories at the final point. At the previous
540 m point, rho=1.0551e-5 kg/m³, U=7,875 m/s and mu=1.2829e-5 Pa s.
Despite the speed, Reynolds number is only about 6,477 per metre.

## What was compared

The [component dossier](../../modeling/aerodynamics/TURBULENT_SHEAR.md)
gives the equations and primary NASA/experimental references. The new
option uses the turbulent reference-enthalpy 1/5-power law. It integrates
the larger of the local laminar/turbulent predictions over the full hull,
then integrates force over the orbit. This envelope is a stated comparison
policy, not a predicted transition location or a rigorous upper bound.

| Length, m | Laminar skin / incident impulse | Corrected envelope | Van Driest II transform check | Uncorrected stress case |
|---:|---:|---:|---:|---:|
| 135 | 9.757% | 9.757% | 9.757% | 25.56% |
| 180 | 9.011% | 9.011% | 9.011% | 29.61% |
| 270 | 8.352% | 8.353% | 8.353% | 36.84% |
| 405 | 7.957% | 8.165% | 8.170% | 46.27% |
| 540 | 7.829% | 8.450% | 8.459% | 54.76% |

The independent Van Driest II transform check substitutes the same
incompressible power law; it is a worksheet check, not a second coupled
optimization. Agreement does not validate the shared extrapolations.

At 540 m, the turbulent reference state has T*=5,259 K and Re_L*=15,824.
The *raw*, fully turbulent reference law gives only 5.96% integrated skin
impulse, below the existing 7.83% laminar result. It is extrapolated into
low reference Reynolds numbers and must not be sold as a turbulence benefit.
The local envelope avoids that credit, yielding 8.45% on the saved geometry.

The corrected models also extrapolate frozen molecular calorics/transport
and planar geometry. The Mach/enthalpy ranges in the cited experiments do
not encompass this vehicle. External wall heating is not closed here.

## Does stronger turbulent drag create a turnover?

Yes in the **deliberately uncorrected stress diagnostic**, whose five
sampled values are below. This removes the compressibility reduction and
subtracts extra propellant from the saved liquid yield, while holding dry
mass fixed. It omits additional power/thermal/reserve/packing requirements.
It is neither a feasible design nor a second constrained optimum.

| Length, m | Laminar feasible cycle, days | Uncorrected propellant-only diagnostic, days |
|---:|---:|---:|
| 135 | 734.97 | 875.12 |
| 180 | 618.67 | 780.24 |
| 270 | 528.15 | 738.29 |
| 405 | 470.85 | 761.12 |
| 540 | 445.48 | 835.71 |

The lowest sampled stress diagnostic is near 270 m; there is no basis to
freeze a 270 m craft from this. It demonstrates that a sufficiently larger
shear penalty can overturn the long-craft preference.

For roughly fixed speed/properties, turbulent side drag scales as
D rho^0.8 L^0.8, whereas collection scales as D² rho. If density increases
approximately with usable length, specific skin drag grows as L^0.6.
That differs fundamentally from the near-constant specific laminar drag.
A finite friction-driven optimum is plausible; its position is not yet
established by a validated exterior-flow model.

## Coupled numerical evidence

SLSQP exit: `Optimization terminated successfully`. Bound hits: L/D.
Final refinement: 1 iteration(s), 1 new forward cycle(s), 89.1 s; plus one seed and five fresh derivative cycles.
Local response tangent preserving the three equalities and active Al-bank cap: -0.0758 payoff days per additional metre. This derivative check also points toward greater length; it is not a long-range extrapolation.
Selected dry mass 2378.169 t; new liquid 390.371 kg/pass; admitted 99.98382%.
Bulk rack peaks (tight replay): 995.20 / 549.90 / 500.52 / 444.90 / 362.56 K.
Tighter replay: 120.2 s, payoff change +0.000108 days, admitted 99.98382%.
Receiver-fill residual -0.00218324 Pa; reserve mass -0.000103644 kg; reserve energy +0.000171235 MJ.
Conservation errors: species 8.53e-12 kg, energy 2.36e-09 MJ.
The five search coordinates, original material/collection/closure constraints
and grouped capacity sizing remain. Each evaluation is one forward cycle.
Initial reserve closure failure after changing drag is corrected by the
optimizer; a favorable diagnostic payoff alone is not accepted.

The current comparison does not implement fixed ammonia coolers, revise
the published v1.0.1 or include product export/circularization.

[Reproduction](README.md) · [Selected inputs/results](comparison_selected.json) ·
[Solver exit](comparison_termination.json) · [Tighter replay](cycles/final_tight.json)
