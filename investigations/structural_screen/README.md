# The hull allowance is not a demonstrated structure

The model's 4 kg/m² outer-hull allowance would make only a **1.48 mm uniform
aluminum shell** at 31.7 m diameter. Assigning that entire allowance to a smooth,
uncut load-bearing shell gives a useful scale check. It does not establish a
manufacturable skin, frame or pressure-hatch structure, and it cannot justify
releasing length as an unrestricted optimization variable.

This offline calculation uses the corrected-blade package register and saved
admission. It changes no primary mass, volume, pressure, attitude or payoff.
The E=70 GPa, density=2,700 kg/m³ and Poisson ratio=0.33 values are representative
aluminum screening inputs, not temperature/fatigue allowables for a selected alloy.

## Axial load path and shell limits

Take the conditional load case in which capture's axial reaction enters at the
mouth, thrust acts oppositely at the tail, and equipment accelerates with the
craft. With x increasing from mouth to tail,

```
a = (D - T)/M
N(x) = a M_left(x) - D.
```

Negative N denotes compression. The cut balance includes inertial relief; it
does not incorrectly treat the orbiting craft as fixed to a ground support.
Tests recover −D before the first mass and −T after the last mass. Actual inlet
deceleration distributes reaction over internal surfaces and fluid inventory,
so this is a specified load-path case, not a reconstructed CFD force map.
Uncaptured-air pressure drag, side shear, fins, thermal loads and motor support
loads are excluded. Their omission does not make this a complete design load.

| Conditional shell/load quantity | Result |
|---|---:|
| Outer radius / thickness | 15.85 m / 1.481 mm |
| Radius-to-thickness ratio | **10,699** |
| Maximum saved admitted-air momentum rate | 324.81 kN |
| Nominal opposing tail thrust | 50.11 kN |
| Peak axial stress in the homogeneous shell case | 2.202 MPa |
| Ideal classical local axial buckling load | 590.40 kN |
| Applied / ideal local buckling load | **0.550** |
| Ideal long-shell ovalization moment scale | 2.546 MN m |

The ideal classical compression result is
`sigma_cr = E t/[R sqrt(3(1−nu²))]`, with `P_cr=2 pi R t sigma_cr`.
It is an elastic perfect-shell benchmark, not an allowable. The apparent
1.82 load factor must not be treated as a safety factor: geometric imperfections,
cutouts, stiffener spacing, local attachments and thermal stress have not been
accounted for. The stress being far below aluminum yield is not sufficient.

[NASA SP-8007 Rev. 2](https://ntrs.nasa.gov/api/citations/20205011530/downloads/20205011530%20Rev%202FINALa%201-2023.pdf),
printed pp. 24–26, gives empirical axial/bending knockdowns with a stated
radius/thickness range below 1,500 and warns about missing data beyond that range.
Equation 16 gives the long-shell ovalization scale used here. It also treats
cutouts, joints, imperfections and combined loading separately. **No empirical
knockdown is extrapolated to 10,699.** Its discussion of pressure stabilization
cannot be used as a constant benefit for a vented outer hull or an emptied tank.

The structural decision is therefore still open: select ring/stringer frames,
an isogrid/sandwich, a pressure-vessel load path, or another explicit arrangement.
Assign its mass and occupied space, then analyze the actual openings and load
introduction. The existing 1 mm minimum pressure-vessel gauge and aggregate
support multipliers do not supply this missing outer-hull construction.

## A flexible-body timescale from the package masses

A Rayleigh–Ritz calculation uses an uncut uniform shell with
`EI=E pi R³t = 1.2973e12 N m²`. Every package is distributed along its registered
axial extent; its transverse centroid inertia is retained. Long tanks and the
hull are not concentrated at one axial point. The complete distribution exactly
preserves charged mass, axial first moment and pitch inertia. Margin remains
proportional to the associated hardware, as in the original register.

The tail thruster envelope is carried on an explicitly **ideal rigid extension**
of the hull-end slope. Translation/rotation cross terms are retained. This gives
the thruster mass leverage without pretending to have designed its support.
No tank-shell stiffness is added: load sharing has not been established.

| Elastic bending mode | 16th-order basis, Hz | 24th-order, Hz | 32nd-order, Hz |
|---|---:|---:|---:|
| 1 | 0.137351 | 0.137350 | **0.137350** |
| 2 | 0.462919 | 0.462872 | **0.462864** |
| 3 | 1.064197 | 1.064094 | **1.064076** |

Two unconstrained rigid modes precede these elastic modes. The first bending
period is **7.28 seconds**. This identifies a timescale an attitude controller,
motor ramp, feed plumbing and deployment mechanism would have to consider.
It is not a prediction of the real craft's mode or damping: opening the shell,
flexible supports, real frames and gas/liquid motion can change it substantially.
The assumed intact cross sections are precisely what the buckling screen has
not qualified. No flight stability conclusion follows from this frequency alone.

The implementation minimizes bending energy against distributed kinetic energy.
For a uniform free–free beam it independently matches the roots of
`cos(beta) cosh(beta)=1` and
`omega=beta² sqrt(EI/mu)/L²` to 2e-6 relative for the first three elastic modes.
The package mass-moment preservation and rigid tail kinematics have separate
tests. These checks establish the numerical beam calculation, not shell validity.
[Hussaini and Amba-Rao's NASA record](https://ntrs.nasa.gov/citations/19780067000)
describes analytical finite-beam solutions including concentrated masses and
boundary conditions; only its abstract is available there, so it is background
rather than a quoted numerical validation table.

## Reproduction and scope

```
.venv/bin/python -m investigations.structural_screen.run
.venv/bin/python -m pytest -q tests/test_structural_screen.py
```

[Results](results.json) retain package, cycle and force hashes; `axial_load.npz`
records the cut-load curve. This joins the [inlet angular-momentum](../attitude_flux/README.md)
and [compressor rotor](../attitude_flux/ROTORS.md) audits. Issue #13 remains open
for actual shell/frame design, shared pressure loads, hatches, damping, moving
fluids, aerodynamic moment maps and controlled flexible flight. A small generic
structural allowance is no longer sufficient evidence to call those resolved.
