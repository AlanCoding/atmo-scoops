# Orbit, atmosphere, export and lifetime

**Status: research stub; not implemented or validated.**

## Scope and interfaces

Atmospheric encounter, uncertain environment, operating orbit and circular-apogee delivery.

## Physics and independent variables to establish

Include finite-thrust trajectories, export/return hardware, mission inventory, component replacement and actual delivered mass payoff.

## Evidence to collect

Atmosphere observations/models, orbital mechanics benchmarks and transport-system engineering studies. Record multiple primary sources, exact page/table, operating range,
measurement uncertainty and what each source establishes. No references or
coefficients have yet been qualified for this subsystem in this dossier.

## Deliverable and validation

Uncertainty scenarios, conservation checks and delivered-payoff model interfaces. Include conservation and limiting cases, independent benchmarks,
applicability bounds and uncertainty propagation before proposing code changes.

## Numerical handoff

Current integration areas: `system.py; two_volume.py; optimization/`. Define inputs, outputs, units and replacement
equations; identify double-counting at interfaces. Keep detailed simulation offline
and supply validated reduced relations to the primary model.

[Research index](../README.md) · [Review workflow](../WORKFLOW.md)

## Completed offline calculations

The [orbit audit](../../investigations/orbit_audit/README.md) identifies the equatorial forcing versus intended sun-synchronous geometry, checks distributed scheduled forces with changing mass, and supplies seasonal illumination envelopes. The [tether family study](../../investigations/tether_orbits/README.md) closes impulsive position/velocity/epoch with finite mother recoil. Neither supplies a qualified delivered-payoff result or changes the published production cycle.

The [tether hardware screen](../../investigations/tether_hardware/README.md)
sizes both cables and a finite counterweight for a separate circular capture
configuration. Its 5:4, equal-length example adds 20,906 tonnes of support under
an explicit factor-three yarn-strength allowance. The earlier point-mass recoil
family must be re-solved with that hardware; static balance does not close a sortie.

The [apogee departure screen](../../investigations/apogee_departure/README.md)
checks whether a matching pickup carrier clears the next atmospheric encounter.
It combines actual finite-thrust trajectory integration with optimistic
power-specific-mass ceilings. The current solar and battery assumptions do not
reach a stated 250 km clearance in the tested policy; a higher-perigee pickup
also has a nonzero relative velocity. Export therefore needs an explicit
departure architecture before a delivered-payoff surcharge can be trusted.
