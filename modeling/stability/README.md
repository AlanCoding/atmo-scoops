# Stability, attitude and flexible-body dynamics

**Status: component momentum screen implemented; complete flight stability remains unvalidated.**

The [inlet angular-momentum study](../../investigations/attitude_flux/README.md)
uses the explicit package inertia and saved admission history. It isolates a
destabilizing capture-flux term, checks it against exact inelastic capture and
quantifies corrective torque. It does not replace aerodynamic derivatives,
actuator allocation or six-degree-of-freedom flight dynamics.

## Scope and interfaces

Distributed hardware/gas mass, skirt/fins, aerodynamic forces and deployment disturbances.

## Physics and independent variables to establish

Distinguish vehicle stability from inlet shock stability. Include changing centre of mass, damping, control authority, bending modes and slosh.

## Evidence to collect

Hypersonic aerodynamic derivatives, structural dynamics and flight/control validation studies. Record multiple primary sources, exact page/table, operating range,
measurement uncertainty and what each source establishes. No references or
coefficients have yet been qualified for this subsystem in this dossier.

## Deliverable and validation

Force/moment maps, loads and control hardware requirements linked to geometry. Include conservation and limiting cases, independent benchmarks,
applicability bounds and uncertainty propagation before proposing code changes.

## Numerical handoff

Current integration areas: `modeling/stability/; modeling/fluid/`. Define inputs, outputs, units and replacement
equations; identify double-counting at interfaces. Keep detailed simulation offline
and supply validated reduced relations to the primary model.

[Research index](../README.md) · [Review workflow](../WORKFLOW.md)

Detailed [flight-study specification](FLIGHT_STUDY.md).
