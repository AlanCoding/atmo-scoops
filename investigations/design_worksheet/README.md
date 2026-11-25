# One-pass design worksheet

The worksheet implements issue #2's input/derived/state/closure accounting layer.
It calls the existing hardware compiler and optional scalar atmospheric-column
root, exports a complete transient configuration, and can audit a saved forward
cycle. It never performs a hidden cycle iteration, optimizer run or automatic
energy/inventory reset.

```sh
PYTHONPATH=. .venv/bin/python investigations/design_worksheet/worksheet.py \
  --cycle results/transient/valve_restore/selected_refined.json.gz \
  --output investigations/design_worksheet/v1_0_1
PYTHONPATH=. .venv/bin/python investigations/design_worksheet/worksheet.py \
  --cycle results/transient/reduced_optimization/dynamic_skin_closed/replay.json.gz \
  --output investigations/design_worksheet/dynamic_skin
# Provisional column-sized input: no cycle means no claimed payoff/feasibility.
PYTHONPATH=. .venv/bin/python investigations/design_worksheet/worksheet.py \
  --config investigations/design_worksheet/dynamic_skin/config.json \
  --batch-kg 7693.341194280605 --output /tmp/atmo-column-worksheet
```

Each directory contains `config.json` (ordinary model input) and `worksheet.json`
(the complete report). Input/source hashes are retained. A supplied cycle must
match every physical configuration field and reproduce compiled mass and gas
volumes. Numerical resolution may differ. A new batch with an old mismatched
cycle is rejected, not credited with the old cycle's feasibility or payoff.

## Order of calculation

1. Validate and expand the input. List every scalar with its role: geometry scope,
   installed design input, capability, initial state, control, numerical setting,
   acceptance target or tolerance. Mark inactive legacy boosted-reserve inputs.
2. If a batch is specified, invert the incident atmospheric column for perigee.
   Check monotonicity and the declared bracket. This is incident air, not useful
   liquid product; it does not establish achievable intake or material survival.
3. Compile racks, compressor hardware, mass, folded packages and chamber geometry.
   Sum an additive volume ledger, with axial locations: gas, rack solids, head/shape
   allowances, compressors, hatch zones, aft packages and packing clearance.
   Rack envelopes are not added again on top of the gas within their pores.
4. Expose the burn/processing/deployment schedule and installed energy/power/thermal
   capacities. No installed rating is silently optimized or reset to observed load.
5. If a matching saved cycle is supplied, audit its integrated supply, useful liquid,
   propellant, closure and conservation. Report electrical use, battery transfers,
   heat rejection, maximum load, minimum charge/reserve and their times.
6. Export the physical input and all mismatches. Only the matching feasible cycle
   can supply an operating-orbit payoff; config-only exports do not claim one.

## Reconstructed references

| Quantity | Published v1.0.1 | Dynamic-shear candidate |
|---|---:|---:|
| Dry mass | 12,840.22 t | 13,514.16 t |
| Incident air per orbit | 6,190.18 kg | 6,993.95 kg |
| Operating-orbit payoff | 306.398724 days | 279.043707 days |
| Internal cylindrical envelope | 224,074.10 m³ | 224,074.10 m³ |
| Additive volume error | < 1e-6 m³ | < 1e-6 m³ |
| Delivered electricity, corrected history integral | 237.6093 MWh | 262.6778 MWh |
| Solar electricity actually used, integrated ledger | 259.5311 MWh | 287.2106 MWh |
| Battery conversion losses, sampled storage changes | 21.9229 MWh | 24.5328 MWh |
| Remaining sampled electrical residual | −0.001074 MWh | −0.000010 MWh |

Actual electrical energy is not nameplate solar power × orbit duration. Solar
stowage, eclipse, curtailment, load timing and battery losses all participate.
Charging is a transfer, not an additional end-use load. Shaft work and radiation
are separate ledger views, not extra demands to add to the electrical table.

The sampled thrust history misses part of the abrupt pulse boundaries. The
worksheet replaces that component's trapezoidal integral with the exact existing
impulse ledger times `Isp*g0/(2*eta_thruster)`. This adds 0.039022 MWh to the current
candidate's sampled load integral. Remaining sampling errors are explicitly
reported and are not used as a replacement for the cycle's integrated energy
conservation audit. Neither physical simulation nor payoff changes.

## Scope boundaries and exposed assumptions

Diameter and L/D remain fixed here. Reserve length is an internal **provisional
input**, not a project requirement: the ledger accepts another partition, but
its automatic sizing is issue #4. The current fixed rack allocation and adjustable
total mass are provided by the existing reduced-coordinate adapter.

The worksheet is an accounting/export layer, not completion of the sizing laws
tracked in #22/#24. Compressor ratings, plant power and solar/battery/radiator
capacities remain explicit inputs until those issues replace them with linked
sizing rules. Pressure target is labeled as an acceptance target, never mislabeled
as a physical pressure actuator. Shell thickness is charged in mass but its
additional displacement is not separately resolved in current geometry; this
limitation is retained in the report instead of hidden by a zero volume residual.
A perfectly adding ledger can still contain an incomplete physical allowance.

Every cycle's closure residual and failed constraint is included. This foundation
allows subsequent deterministic sizing changes to expose their consequences
without repeatedly copying budgets by hand or silently mixing design versions.
