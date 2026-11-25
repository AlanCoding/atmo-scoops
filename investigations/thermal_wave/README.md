# One-through front-rack thermal wave

A spatial cooler can deliver cold gas while its leading solid is already hot.
In this **one-through flow hypothesis**, the leading SiC cell reaches the
provisional 1,000 K cap with an enthalpy-equivalent rack temperature of only
344 K. This identifies a geometry and local-capacity question that a blended
rack temperature cannot answer. It is **not a predicted failure temperature or
flight limit**: the hot entrance is outside the validated continuum transport
regime, and the actual inlet may recirculate gas substantially.

![Conditional thermal wave](thermal_wave.png)

The source is the corrected-blade-count restored reference: 382.65 tonnes of
SiC, 3.579 m rack flow depth, 706.86 m² frontal area, 1.432 mm plates, 28.956 mm
clearance, four offset rows, and 166,509 m² wetted faces. Initial solid temperature
is 300.031 K. The calculation uses the source's actual admitted-flow and front
pressure histories, plus its incoming atmospheric enthalpy and encounter speed.
It does not recompute inlet capture or compressor flow in response to the new
outlet temperature.

## Separate gas and solid balances

The gas traverses the plate length once. Its local equilibrium enthalpy carries
both sensible and chemical energy. Each segment solves

```
mdot dh_g/dx = −h_conv a_surface (T_g − T_s)
m_cell dh_s/dt = mdot (h_g,in − h_g,out) + axial conduction
```

A piecewise-caloric plug-flow integral exactly traverses the tabulated h(T)
intervals at a cell's fixed wall temperature and heat-transfer coefficient.
It cannot overshoot the wall at high NTU. The solid uses temperature-dependent
SiC enthalpy, explicit midpoint time integration and conservative axial
conduction. Heat lost by the gas is exactly the heat gained by the solid;
internal conduction sums to zero. No recombination energy disappears.

The gas is quasi-steady at prescribed pressure. At the reported cap points its
residence is about 0.06–0.14 s, shorter than the evolving encounter. Gas holdup,
pressure dynamics, finite reaction rates and momentum are not solved here.
The 40 W/(m K) solid conductivity is the existing capability assumption.
Continuous axial conduction is credited even across row boundaries, which is
optimistic for separated offset plates. No direct leading-edge impingement,
thermal stress, oxidation or radiation during collection is included.

Gas transport uses frozen cp, Sutherland viscosity, Pr=0.71, Nu=7.54 and the
existing harmonic accommodation screen. The physical-gap case uses the actual
clearance; the equivalent-gap comparison retains the current smaller effective
thermal spacing. These are declared transport hypotheses, not calibrated
reacting or transitional-Knudsen correlations. Quarter conductance is a sensitivity,
not an empirical confidence bound.

## Same inventory, different heat-transfer hypotheses

Every run stops when its leading solid reaches 1,000 K; this is a conservative
study cap, not SiC melting or a measured reusable allowable. The runs therefore
cover different fractions of the pass and are not full-pass heat totals.

| Transport hypothesis | Cap time relative to perigee, s | Mean solid, K | Enthalpy-equivalent solid, K | Gas outlet, K | Heat stored by then, GJ |
|---|---:|---:|---:|---:|---:|
| Physical gap, refined | −111.10 | 332.77 | 344.40 | 300.03 | 12.22 |
| Physical gap, conductance ×0.25 | −32.25 | 492.24 | 515.61 | 435.64 | 70.06 |
| Existing equivalent thermal gap | −120.00 | 325.12 | 334.81 | 300.03 | 9.45 |

The ordinary mean is an arithmetic mass-weighted temperature. The separate
enthalpy-equivalent value is the temperature obtained by redistributing the
actual solid energy uniformly; nonlinear cp makes them different.

At each case's cap:

| Hypothesis | Front pressure, Pa | Flow, kg/s | Equilibrium incoming temperature, K | Hot-passage Kn | Hot-passage Mach |
|---|---:|---:|---:|---:|---:|
| Physical gap, refined | 61.20 | 11.15 | 5,232 | 0.121 | 0.379 |
| Quarter conductance | 322.45 | 36.85 | 5,609 | 0.0246 | 0.245 |
| Equivalent thermal gap | 47.58 | 9.10 | 5,180 | 0.154 | 0.396 |

**These hot-entry diagnostics do not qualify a no-slip, low-Mach channel model.**
They differ substantially from diagnostics computed using the already cooled,
well-mixed chamber temperature. The harmonic accommodation expression is a
screen, not proof of transitional-flow behavior. The reliable conclusion is
that spatial heat placement, hot transport and local solid capacity must be
resolved together; these numbers are not a new material/perigee constraint.

## What this means for geometry

High total exchanger effectiveness alone is insufficient. In a one-through
arrangement, the front can absorb most of the early heat while much of the rear
solid remains unused. More axial conduction, graded thickness/capacity, changed
flow distribution or deliberate recirculation could redistribute that load;
each would need its own mass, pressure-loss and heat-transfer accounting.

A well-mixed plenum is a different limiting hypothesis. Incoming gas could
entrain already cooled gas and return repeatedly to surfaces before reaching
the compressor. Establishing that recirculation and its associated pressure
loss requires an inlet/mixing analysis. This investigation does not silently
replace that geometry with plug flow, or claim that the blended model is always
wrong. It explains why changing only a Nu coefficient is not a complete update.

## Verification and references

The physical-gap cap times at 64/128/256/512 cells are −109.60/−110.60/−110.975/
−111.10 s. The last refinement changes the result by 0.125 s. At 128 cells,
reducing the time step from 0.05 to 0.025 s changes the crossing by 0.025 s.
Energy residuals remain below 0.0001 J on gigajoule heat transfers. These checks
establish numerical conservation/convergence of the stated hypothesis, not its
physical transport validity.

A 100-point independent Cantera holdout gives a maximum equilibrium-table
inverse-temperature error of 5.45 K and enthalpy error of 79.1 kJ/kg over its
sampled domain. Interpolation error is much smaller than the unresolved transport
and mixing uncertainty, but is reported rather than hidden.

- [Almtireen et al. (2020)](https://www.mdpi.com/2072-666X/11/4/361)
  is a methodological comparator for separate spatial gas/matrix energy
  balances and comparison with a fuller flow model. Its cryogenic geometry
  does not validate scoop coefficients.
- [Cantera's thermodynamic FAQ](https://cantera.org/stable/userguide/faq.html)
  distinguishes frozen-composition cp from the equilibrium enthalpy derivative.
  The latter is represented here through h(T,p), while frozen cp is used in the
  declared transport approximation.
- [The channel benchmark](../channel_hydraulics/README.md) derives the continuum
  plate limits and explains the separate evidence requirement for thermal
  spacing and rarefaction.
- [The earlier axial-solid calculation](../front_rack_tip/AXIAL_MODEL.md)
  redistributes a saved heat budget under an imposed edge flux. This calculation
  instead deposits heat through a resolved one-through gas enthalpy path.

[Exact results and input/artifact hashes](results.json). The accepted cycle and
publication assets are unchanged; there is no new payoff claim. Issues #5 and
#9 retain the spatial inlet/transport qualification work.

```
.venv/bin/python -m investigations.thermal_wave.run --nodes 128 --dt .05
.venv/bin/python -m investigations.thermal_wave.run --nodes 256 --dt .025
.venv/bin/python -m investigations.thermal_wave.run --nodes 512 --dt .025
.venv/bin/python -m investigations.thermal_wave.run --nodes 128 --dt .05 --factor .25
.venv/bin/python -m investigations.thermal_wave.run --nodes 128 --dt .05 --thermal equivalent
.venv/bin/python -m investigations.thermal_wave.report
.venv/bin/python -m pytest -q tests/test_thermal_wave.py
```

Runs refuse to overwrite completed evidence. Use a clean copy or a new result
location when regenerating the saved cases.
