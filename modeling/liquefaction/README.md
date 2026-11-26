# Coast refrigeration and liquefaction

**Status: process-design research stub. A reduced duty/capacity model is implemented in the transient cycle; a complete process and its hardware scaling remain unvalidated.**

The [real-state reverse-Brayton investigation](../../investigations/cryogenic_process/README.md)
now provides a finite-recuperation circuit, explicit pressure-loss and expander
energy balances, a laboratory design/measurement comparison, and pure-product
enthalpy/exergy bounds. It does not supply a separation column, qualified
hardware mass, or replacement whole-cycle payoff.

The [finite product-train reconstruction](../../investigations/cryogenic_process/PRODUCT_TRAIN.md)
compares that circuit family with the saved coast load. With 200/130 K precooling
and separate condensation levels, its example needs 57.19 GJ refrigeration and
27.84 MW peak against the saved 33.11 GJ and 15.64 MW rating. Higher recuperator
effectiveness trades work for much larger conductance. These prescribed-flow
comparisons do not provide a new receiver history, separator or accepted payoff.

The [same-product pressure comparison](../../investigations/cryogenic_process/PROCESS_PRESSURE.md)
adds real product-boost compression, pressure-dependent melting limits, finite
liquid subcooling and a 1-bar delivery valve. A 5-bar example reduces the imposed
coast plant load from 61.16 to 51.07 GJ while retaining all liquid, but still
exceeds the saved refrigerator rating. Circuit count, recuperator size and
hardware remain explicit costs; this is not a new coupled payoff.

The [capacity-limited forward-cycle comparison](../../investigations/cryogenic_process/DRAWDOWN.md)
now lets the receiver respond to that work at unchanged installed power.
The finite 1/5-bar examples recover 99.3065%/99.9184% of their processing batch,
with 25.17/2.96 kg vented at shutdown. Existing numerical closure passes; cold-box
hardware, separator recovery and multi-pass storage remain unqualified. The
primary defaults and published payoff are unchanged.

The [finite recuperator-core sizing](../../investigations/cryogenic_process/RECUPERATOR.md)
adds straight rectangular passages, fin and axial conduction, real-Neon states,
pressure loss and physical metal/fluid volume. At a 400 K, 1 kg/s air design
point the 5-bar example requires 90.0 t of core metal at 98% effectiveness,
or 355.5 t at 99.5%. These are core-only screens with explicitly unqualified
dense-Neon transport and separate hardware costs; the 149.83 t whole-plant
allowance is not validated by them.

The [five-batch product-storage calculation](../../investigations/cryogenic_process/STORAGE.md)
now closes both liquid and vapor inventory through fill and export. It
distinguishes ambient-heat refrigeration from displaced-vapor condensation,
sizes 23.52 m³ for the example, and identifies the existing generic holding
load that a finite model must replace. It does not qualify tank hardware or
the separator supplying these pure products.

The [current optimized receiver/plant readout](../../investigations/staggered_stage_a/RECEIVER_COAST.md) records actual draw-down, processing limits, energy use, and the distinction between withdrawal and final venting. This is an audit of existing equations, not a new plant model.

## Scope and interfaces

Cooled receiver gas through coast compression, process buffer and cryogenic product.

## Physics and independent variables to establish

Select a conventional process and justified operating pressure. Resolve real-fluid states, heat exchangers, pinch points, refrigerator work and rejection; distinguish gas feed compressor from refrigerant machinery.

## Evidence to collect

Multiple air/nitrogen liquefaction plants and space cryocoolers with throughput, efficiency, temperatures and mass boundaries. Record multiple primary sources, exact page/table, operating range,
measurement uncertainty and what each source establishes. No references or
coefficients have yet been qualified for flight hardware. The linked circuit
study identifies Lee et al.'s neon refrigerator and ASHRAE phase-property
context with explicit limits on transfer to this spacecraft.

## Deliverable and validation

Process state diagram, mass/energy closure, scale/duty-dependent installed masses and uncertainty. Include conservation and limiting cases, independent benchmarks,
applicability bounds and uncertainty propagation before proposing code changes.

## Numerical handoff

Current integration areas: `process.py; two_volume.py`. Define inputs, outputs, units and replacement
equations; identify double-counting at interfaces. Keep detailed simulation offline
and supply validated reduced relations to the primary model.

[Research index](../README.md) · [Review workflow](../WORKFLOW.md)
