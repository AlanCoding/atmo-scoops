# Pressure chambers, hull and stability structure

**Status: conditional load and flexible-body screens implemented; no qualified structure.**

The [package-derived shell/beam study](../../investigations/structural_screen/README.md)
turns the current 4 kg/m² allowance into an explicit, optimistic uncut-aluminum
comparison. It finds radius/thickness 10,699, outside the empirical knockdown
range in NASA SP-8007, and a first ideal bending period of 7.28 s. It preserves
the package mass distribution and uses inertial relief in its axial cut balance.
This does not select a frame, hatch or shared pressure-vessel load path.

The [inlet momentum study](../../investigations/attitude_flux/README.md) identifies
an incidence-dependent angular-momentum term; [rotor bookkeeping](../../investigations/attitude_flux/ROTORS.md)
adds compressor reaction and gyroscopic requirements. Neither substitutes for
an aerodynamic derivative map or a controlled six-degree-of-freedom solution.

## Scope and interfaces

Independent chamber depths/bores, pressure histories and shared load paths.

## Physics and independent variables to establish

Separate pressure membrane, minimum gauge, buckling, bending, thermal stress and fatigue. Compare shared tank/hull construction against separate shells.

## Evidence to collect

Pressure-shell tests and aerospace structural mass examples, with allowable stress and load cases. Record multiple primary sources, exact page/table, operating range,
measurement uncertainty and what each source establishes. NASA SP-8007 Rev. 2
is annotated in the shell study; its empirical knockdown must not be transferred
outside its stated range. No flight allowable or fatigue life is qualified.

## Deliverable and validation

Geometry-dependent mass envelopes including empty tanks, pressure hatches and fin loads. Include conservation and limiting cases, independent benchmarks,
applicability bounds and uncertainty propagation before proposing code changes.

## Numerical handoff

Current integration areas: `transient/hardware.py` and the offline package register. Define inputs, outputs, units and replacement
equations; identify double-counting at interfaces. Keep detailed simulation offline
and supply validated reduced relations to the primary model.

[Research index](../README.md) · [Review workflow](../WORKFLOW.md)
