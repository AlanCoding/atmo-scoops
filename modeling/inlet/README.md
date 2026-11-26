# Inlet, shock, diffuser and leakage

**Status: equilibrium and finite-rate component studies; reacting inlet map unqualified.**

The [equilibrium comparison](../../investigations/reacting_inlet/README.md)
balances elements and stagnation/mixing enthalpy. The
[neutral Air-5 quench calculation](../../investigations/reacting_inlet/KINETICS.md)
then separates finite-rate chemical heat from the initially removed sensible
energy, with a documented rate-source cross-check and independent conservation
tests. It is a single-temperature closed batch, not a shock or catalytic-wall
solution. Primary gas-property/capture reduction still needs transport and
reaction/particle-count closure before incorporating these results.

The [LN₂ mixing histories](../../investigations/reacting_inlet/MIXING_KINETICS.md)
compare two chemical preparations at identical elemental/enthalpy inventory.
At 15:1, injection after dissociation initially gives 375 K but reheats toward
1,640 K, with significant atomic oxygen during the minute-long comparison.
An ideal molecular preparation has much less atomic oxygen over that interval.
This motivates resolving injector/reaction timing; neither is a demonstrated
upstream mixing mechanism or surface-protection result.

## Scope and interfaces

Freestream state and geometry to compressor-face total/static states, admission and reverse leakage.

## Physics and independent variables to establish

Resolve starting/unstart, rarefaction, non-equilibrium chemistry, rack obstruction and suction-dependent recovery. Keep CFD offline; generate reduced maps.

## Evidence to collect

Hypersonic inlet tests and rarefied-flow benchmarks with geometry and flow conditions. Record multiple primary sources, exact page/table, operating range,
measurement uncertainty and what each source establishes. The chemistry study
annotates NASA RP-1232 and the SU2 Air-5 implementation, including discrepancies
in the published parameter table. Neither establishes this inlet's heat flux,
pressure recovery, erosion or lifetime.

## Deliverable and validation

Conservative transient mass/energy maps, shock clearance and leakage limits. Include conservation and limiting cases, independent benchmarks,
applicability bounds and uncertainty propagation before proposing code changes.

## Numerical handoff

Current integration areas: `inlet.py; modeling/fluid/`. Define inputs, outputs, units and replacement
equations; identify double-counting at interfaces. Keep detailed simulation offline
and supply validated reduced relations to the primary model.

[Research index](../README.md) · [Review workflow](../WORKFLOW.md)
