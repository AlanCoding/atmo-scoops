# Warm heat exchangers, fluid loops and radiators

**Status: optional real-fluid thermal inventory integrated; complete transport/radiator hardware remains unvalidated.**

## Scope and interfaces

Residual compressor, refrigeration and electrical heat to deployed radiators.

## Physics and independent variables to establish

Confirm ammonia or alternative fluid pressure/phase limits. Resolve exchanger conductance, coolant flow, pump head, freeze protection, radiator temperature gradients and view factors.

## Evidence to collect

Space radiator and fluid-loop test data, distinguishing panels, plumbing, coolant and deployment mass. Record multiple primary sources, exact page/table, operating range,
measurement uncertainty and what each source establishes. The linked packaging dossier records reviewed sources and their limits; no complete vehicle packaging coefficient is qualified.

## Deliverable and validation

Transient heat balance, pump power, radiator areas and full installed mass with uncertainty. Include conservation and limiting cases, independent benchmarks,
applicability bounds and uncertainty propagation before proposing code changes.

## Numerical handoff

Current integration areas: `process.py; two_volume.py; physical_cycle.py`. Define inputs, outputs, units and replacement
equations; identify double-counting at interfaces. Keep detailed simulation offline
and supply validated reduced relations to the primary model.

[Research index](../README.md) · [Review workflow](../WORKFLOW.md)

## Close-pass volume research

[Radiator and fluid-loop package boundaries](PACKAGING.md).

[Saved-cycle phase and heat-path audit](../../investigations/thermal_recovery/README.md): the buffer reaches 429.59 K, above ammonia’s critical temperature; a common-temperature liquid-ammonia interpretation is invalid.

## Finite water accumulator

The [implemented inventory and coupled comparison](../../investigations/thermal_recovery/WATER_STORE.md)
conserve total water/nitrogen/shell internal energy in a rigid diaphragm vessel.
Pressure follows finite liquid expansion, and vessel/support mass plus cubical
module envelopes enter the primary compiler. The generic store remains the
default. The [equation code](../../atmo_scoops/transient/warm_store.py) has bounded
real-property tables and a pressure-rating constraint; it does not supply a
free pump, isothermal radiator surface, or qualified diaphragm.

Independent inputs are water inventory (`warm_store_kg` in this optional mode),
initial fill pressure, gas void fraction, pressure rating and module count.
Shell density, allowable stress, heat capacity and support allowance are explicit
capabilities. Initial temperature is the conserved state's reference condition.
Pressure, gas charge, shell thickness, containment mass and package volume are
outputs. Pressure is not an independently imposed temperature history.

## Radiator-side transport

The [finite tube-and-fin calculation](../../investigations/thermal_recovery/RADIATOR.md)
resolves real-water axial cooling, nonlinear transverse fin conduction, liquid
film and bond resistance, smooth-pipe/header losses, pressure skins, loop fluid
and package envelopes. Its 441 K reference rejects 68.95 MW against an
isothermal-area estimate of 99.03 MW. Pumping is 0.228 MW. This is a component
map with analytic/resolution checks; 28.5 s branch residence and 66 t of loop
water prevent treating it as a storage-free multiplier in a transient replay.

The [transient network](../../investigations/thermal_recovery/TRANSIENT_RADIATOR.md)
carries water mass/energy, accumulator gas expansion and finite radiator metal
through five component cycles. Its [primary-cycle adapter](../../investigations/thermal_recovery/WARM_COUPLED.md)
adds explicit pump allocation, live heat-sink feedback, receiver displacement
and complete-state handoff. These are conditional engineering calculations;
pressure skins, distributed heat pickup and deployment/lifetime qualification
remain separate from numerical conservation and recurrence.
