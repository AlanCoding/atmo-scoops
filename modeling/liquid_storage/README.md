# Cryogenic product storage and transfer

**Status: finite equilibrium storage screen implemented offline; flight tank,
acquisition and transfer hardware remain unvalidated.**

The [five-cycle inventory investigation](../../investigations/cryogenic_process/STORAGE.md)
uses the saved new-liquid history and real saturated N₂/O₂/Ar states. It
counts vapor displacement, heat-leak evaporation, finite refrigeration and
restoration of both phases after liquid export. Five example batches require
23.52 m³ with a 1% heel and 10% final ullage, versus the retained 20.35 m³.
The source's generic 1 kW cold holding load is already charged: finite tank
refrigeration must replace that allowance when coupled, not duplicate it.

## Scope and interfaces

Liquid tanks, insulation, pumps, valves and transfer interfaces.

## Physics and independent variables to establish

Account for phase equilibrium, heat leak, boiloff, acquisition in microgravity, slosh and repeated export.

## Evidence to collect

Flight cryogenic storage/transfer hardware and thermal-vacuum measurements with geometry and duration. Record multiple primary sources, exact page/table, operating range,
measurement uncertainty and what each source establishes. No references or
coefficients have yet been qualified for flight hardware in this dossier.
The linked investigation includes Fermilab's thermal-vacuum MLI measurements
and independent nitrogen boiloff volume correction, with their applicability
limits. Its 2 m module-envelope choice and larger heat-leak scenarios remain
explicit design inputs.

## Deliverable and validation

Tank/insulation mass, boiloff and transfer power/losses versus inventory and cycle. Include conservation and limiting cases, independent benchmarks,
applicability bounds and uncertainty propagation before proposing code changes.

## Numerical handoff

Current integration areas: `physical_cycle.py; process.py`. Define inputs, outputs, units and replacement
equations; identify double-counting at interfaces. Keep detailed simulation offline
and supply validated reduced relations to the primary model.

[Research index](../README.md) · [Review workflow](../WORKFLOW.md)
