# Exact homogeneous-air coordinates

This numerical option removes constituent-mass directions that a fixed-composition
trajectory cannot reach. It does not replace thermodynamic properties, hold
pressure or temperature fixed, or solve a different collection balance.

For an inventory with mass fractions y=(0.755,0.232,0.013),

```
m_species = y m_total
C m_species = sum(m_species)
E m_total = y m_total
C E = I
```

All incoming and outgoing streams in the zero-mixing nominal cycle have that
same composition. Thus the species balance preserves this linear subspace.
The reduced ODE is `zdot = C f(t,E z)`. Gas energies, solid energies, rotor
energies, battery and warm-store energies, and every diagnostic ledger remain
explicit. Seven three-species inventories become seven total masses, reducing
physical integration coordinates from 40 to 26. Exported trajectories and
actual-state handoff still contain all 40 physical entries.

The full-species formulation remains the default. `state_coordinates=fixed_air`
is explicit and rejects mixing, a changed atmospheric composition, or initial
inventories outside the invariant subspace. It also checks the invariant source
relation during integration, so a future selective-processing branch cannot
silently discard a composition change. Pure roundoff from encoding is measured
and reported; there is no residual-inventory reset or iteration to closure.

This matters numerically near vacuum. Independently perturbing three constituent
masses gives a stiff solver composition derivatives that are irrelevant to the
fixed-air trajectory; constituent clipping can also leave tiny artificial
composition imbalances. Integrating one total mass avoids those directions.
It is a change of basis justified by the balance equations, not an assertion
that all future designs have fixed air composition.

## Verification and scope

Tests establish the linear identities, dense-output reconstruction, energy and
ledger preservation, incompatible-state rejection, and unchanged full mode.
The source is the corrected-blade-count restored checkpoint. Paired power-only
and pressure-coupled forward trials use the original tolerances, 300-second
runtime cap and 250,000-RHS cap. Tighter replay and conservation determine
acceptance; an incomplete trajectory supplies no payoff.

```
.venv/bin/python -m investigations.fixed_composition.run power_only
.venv/bin/python -m investigations.fixed_composition.run pressure
.venv/bin/python -m investigations.fixed_composition.run power_only --rtol 2e-9
.venv/bin/python -m investigations.fixed_composition.run pressure --rtol 2e-9
```

Changing coordinates does not validate the provisional plate thermal spacing,
continuum resistance outside its domain, or compressor map. Those remain the
separate physical questions in #5 and #6.

## Measured comparison

| Quantity | Full species | Fixed air | Fixed air, tighter |
|---|---:|---:|---:|
| Relative integration tolerance | 1e-8 | 1e-8 | 2e-9 |
| Operating payoff, days | 364.97087246 | 364.97087343 | 364.97093093 |
| Runtime, seconds | 124.38 | 111.18 | 143.86 |
| RHS evaluations | 157,584 | 130,219 | 165,907 |
| Physical/closure constraints | pass | pass | pass |

The coordinate-change difference is 0.000000974 day; tighter replay differs by
0.0000575 day, comparable to the existing reference's tolerance sensitivity.
Initial encoding changes no values in this case. The maximum fixed-composition
flux residual is 4.34e-15 kg/s. All gas, reserve and product inventories remain
in the conservation audit.

**The pressure-coupled case still does not complete within 300 seconds.** It
progresses through the main collection pulse and stalls near +226 s. Removing
redundant composition directions is useful and validated, but is not the root
cause of that separate tail problem. No pressure-mode payoff is reported.

[Exact comparison](results.json), [immutable evidence](evidence.json) and
`primary_source.zip` preserve this checkpoint before further physical or numerical
changes. The thermal/hydraulic qualification issues remain open.
