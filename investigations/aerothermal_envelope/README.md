# Exterior shear and heat: conditional transition comparisons

The reference's hot-property Reynolds number is too small to use an ordinary
fully turbulent flat-plate formula as a credible upper drag bound. This matters:
blind application would **reduce** the predicted drag. This investigation exposes
that extrapolation rather than allowing an optimizer to profit from it.

The calculation preserves the saved pressure-family geometry, orbital forcing
and hardware. It replaces the source skin contribution when computing the
required impulse difference; it does not add a second skin penalty. Inlet and
spillage momentum remain separate. Fin/base pressure forces need geometry and
are not buried in a skin coefficient.

## Equations and domains

Unroll the exterior into one plate of width pi D and length L. Compute frozen-air
reference enthalpy and reference density/viscosity as in the
[existing laminar model](../../modeling/aerodynamics/FLAT_PLATE_SHEAR.md).
For an explicitly chosen transition position x_t, integrate the local shear:

```
Cf_laminar(local) = (rho*/rho) 0.664 / sqrt(Re*_x)
Cf_turbulent(local) = (rho*/rho) 0.0592 / Re*_x^0.2
F = pi D integral[tau(x) dx]
St = Cf_local / (2 Pr^(2/3))
q_wall = St rho U (h_recovery - h_wall)
```

Laminar recovery uses sqrt(Pr); turbulent recovery uses Pr^(1/3). Each branch's
reference enthalpy is calculated separately. Running length for the turbulent
branch remains measured from the lip. The implementation analytically integrates
the x^-1/2 and x^-1/5 laws, so the leading-edge mathematical singularity does not
create a mesh-dependent infinite force. This still does not resolve the physical
leading edge.

[NASA TP-2914, §4.2, equations 53–55](https://ntrs.nasa.gov/api/citations/19890017745/downloads/19890017745.pdf)
records the reference-enthalpy and turbulent-friction approximation and its
Reynolds-number range. [NASA TM-2019-220147, p.22, equations 48–49](https://ntrs.nasa.gov/api/citations/20190001795/downloads/20190001795.pdf)
discusses the Colburn heat/momentum analogy and cautions about applying it outside
its boundary conditions. These relations are screening equations, not validation
of reacting hypersonic flow around our finite-radius body.

## Same 31.7 m diameter, 317 m length, approximately 85 km perigee

At a prescribed 600 K wall:

| Assumed surface state | Skin impulse, MN s | Wall heat, GJ/pass | Peak area-average heat flux, kW/m² |
|---|---:|---:|---:|
| Laminar throughout | 1.151 | 4.710 | 0.573 |
| Prescribed transition halfway | 1.099 | 4.562 | 0.603 |
| Turbulent formula throughout | 0.669 | 2.893 | 0.466 |

The last two rows **must not be adopted as improved predictions**. Their peak
reference Reynolds number is only about 6,566; the fully turbulent law is being
extrapolated below a developed turbulent regime. The frozen molecular property
conversion itself reaches roughly 5,000 K, where reacting transport and curvature
also matter. The table is a diagnostic of an invalid shortcut, not a confidence
interval or physically rigorous lower/upper envelope.

The laminar row reproduces the existing shear equation independently. Small
source-grid differences correspond to only about 0.01 kg propellant. Its surface
heat is **0.149 MJ/m²** integrated over the pass. This is separate from mechanical
drag work integral(F U dt). It must either radiate from the exterior, enter a
thermal-protection layer, or enter an explicitly connected thermal system.
The calculation does not silently charge it to the internal rack or count it
twice as compressor heat. A prescribed wall temperature is not a wall thermal
solution or a selected insulation thickness.

The report computes extra reboost impulse, propellant, electric energy, power
and retained thruster heat for every scenario using the original Isp, efficiency
and finite-burn factor. These are **unchanged-hardware demands**, not resized or
periodically closed payoff estimates. Negative demands in the invalid turbulent
rows are not credits. The existing hardware's reserve and warm-store margins
cannot establish closure for a new aerodynamic law without a forward replay.

## Roughness, rarefaction and geometry

A supplied roughness height produces a trailing-edge k+ diagnostic in reference
properties. At 1 mm roughness it is about 0.0014 in this scenario. No empirical
roughness multiplier is invented, and k+ does not predict hypersonic transition
from steps, lip disturbances or shock interactions. Those are separate effects.

The independent collisionless grazing-plane limit is
`tau = alpha rho U sqrt(R T/(2 pi))`, derived from incident molecular number flux
and tangential momentum accommodation. It is evaluated separately for alpha
0, 0.5 and 1. It is neither added to continuum shear nor spliced into it with an
arbitrary crossover. The low-density pass tails require a kinetic transition
model. Diameter-based Knudsen diagnostics cannot qualify the lip boundary layer.

The next justified upgrade is an axisymmetric reacting/rarefied exterior model
with actual inlet-edge states and a wall thermal network. A flat-plate formula
can remain an explicitly conditional capability for reduced studies, but it
cannot establish a hard lower-altitude/material limit. Issue #8 remains open for
that physical-domain closure and its coupled replay.

## Reproduction

`.venv/bin/python -m investigations.aerothermal_envelope.run` writes
[exact scenarios and accounting](results.json). Tests verify the independent
laminar limit, spatial integration, heat/work distinction, and zero/accommodation
scaling. This original comparison changes no production equation or published asset.

The subsequent [finite-wall cycle comparison](WALL_CYCLE.md) implements an optional
wall energy state, passive emission, explicit thermal connection and realized
side-shear impulse in the primary cycle. It preserves the disabled reference and
the frozen publication. Its periodic, tighter-replayed isolated-wall case is
conditional; reacting/rarefied shape aerodynamics remain open.
