# Length and the internally sized reserve

Increasing L/D from **10 to 10.4** improves the conditional operating-orbit payoff
from **278.55808 to 277.71221 days**. Both diameter and receiver pressure stay
fixed. The extension from the initial 10.2 boundary to 10.4 keeps improving;
**this study finds no finite-length optimum**. It does not qualify a longer
structure, inlet or leading edge for flight.

| Quantity | L/D 10 | L/D 10.2 | L/D 10.4 |
|---|---:|---:|---:|
| Overall length, m | 317.00 | 323.34 | 329.68 |
| Internally sized reserve length, m | 106.63 | 110.38 | 113.97 |
| Main receiver physical depth including heads, m | 162.26 | 164.78 | 167.46 |
| Main receiver gas space, m³ | 86,068.87 | 87,381.18 | 88,779.66 |
| Perigee, km | 84.99924 | 84.90026 | 84.79854 |
| Dry mass, tonnes | 13,725.15 | 13,941.32 | 14,167.20 |
| New liquid per pass, kg | 3,627.94 | 3,690.46 | 3,756.12 |
| Payoff, days | 278.55808 | 278.14928 | 277.71221 |
| Minimum feed capacity / demand | 1.04438 | 1.05243 | 1.05516 |
| Captured fraction | 99.97044% | 99.97030% | 99.97123% |
| First valve opening, seconds from perigee | −56.33 | −55.06 | −54.02 |
| Reserve pressure at that event, Pa | 1,479.36 | 1,521.83 | 1,557.31 |

Receiver peak pressure remains approximately **5,117.95 Pa**. The reserve has
only its original valving connection; no extra compressor is added. Its preload
grows from 3,035 to 3,261 kg. Added hull length is shared between more production
storage, a larger propulsion reserve, larger racks and folded equipment. It does
not all become receiver gas volume.

![Receiver and reserve histories](histories.png)

## Method and volume accounting

`worksheet.compile_partition` solves a reduced two-equation partition: main
receiver gas volume matches the target batch at the saved receiver temperature,
and the finite pre-catch feed calculation has a nominal 5% flow margin. Perigee
comes from integrated atmospheric supply. **The reserve calculation uses thrust
demand at that new perigee**, including side shear and finite-burn penalty.
Bus/battery peak ratings and their packaging enter the partition before its
volume residual is evaluated. These checks prevent apparently cheap extra
volume from omitting its associated reserve or power equipment.

The worksheet is a boundary-history approximation. Explicit outer corrections
then change batch and reserve starting state, with one full cycle per candidate.
They do not change the pressure target to make an error disappear. Total rack
fractions stay fixed; nominal total rack inventory follows the worksheet batch.
The correction leaves that selected rack inventory fixed and resizes the
extensive processing/power hardware with its small batch adjustment.

The saved comparison contains the complete five gas volumes, physical depths,
axial positions, folded equipment packages, barrel/head material occupancy and
remaining structural clearance. Barrel metal occupies the existing outer radial
allowance; heads occupy the existing shape allowance. The ledger does not debit
these volumes from gas space twice. Main receiver narrowing still pays for
folded packages. Side shear, hull mass and pressure-vessel structure all increase
with length in the actual hardware compiler.

## Numerical acceptance and what is not optimized

This is an **outer length continuation**, not a claim that a continuous global
optimizer selected L/D 10.4. The first range ends at 10.2; extending to 10.4
checks the direction beyond that boundary. Installed bank topology, nominal
suction/head allocation, apogee, Isp, burn duration, material fractions and plate
dimensions remain the declared conditional choices. Broad bank resizing and
structural/stability limits can change this direction.

All three selected cycles pass the original collection, supply and periodic
constraints. The 10.2 case uses ordinary resolution. The 10.4 case has an
independent replay at rtol 1e−9 / 2.5 s maximum step; payoff changes only
**0.0000392 day**, below the predeclared 0.001-day check. Six new design-cycle
integrations completed: two initial cases, three visible corrections and one
tighter replay. No timeout or integration failure occurred. Initial candidates
failed reserve closure and were not counted as accepted designs.

The exterior laminar shear impulse / captured-air impulse changes only from
2.0560% to 2.0576%. Within this narrow family, density rises with the additional
batch. The model's approximately square-root dependence on density and length
therefore does little to create an increasing shear cost per kilogram collected.
An unresolved bending, stability, thermal, deployment or transition limit must
not be replaced by an invented finite-length optimum.

The input validator now admits exploratory L/D 8–15 at the same 30 m bore /
31.7 m outside diameter. Those endpoints are software study limits, not physical
survival bounds. Only 10–10.4 is validated here. The #8/#13 qualification gates
still apply before calling a length choice an engineered flight design; they do
not prevent a conditional sensitivity calculation.

## Provenance and reproduction

The only primary-model change is the geometry validator. `provenance.py` retains
historical equation hashes through an **exact byte-checked replacement of that
one validation statement**. Any other edit to that file, or any physical module,
changes the hash. The archived prior validator is evidence, not executable code.
This does not grandfather new L/D inputs: each new case has its own full cycle.

- [Exact comparison and volume ledger](../../results/transient/length_sizing/comparison.json).
- [L/D 10.4 selected input](../../results/transient/length_sizing/10.4/selected_config.json)
  and [tighter full history](../../results/transient/length_sizing/10.4/replay.json.gz).
- [L/D 10.2 full history](../../results/transient/length_sizing/10.2/selected.json.gz).
- `worksheet.py`: reduced partition and column root.
- `restore.py`: one explicit measured-Jacobian correction per invocation, with a
  declared trust region; input, correction and actual residual are saved.
- `report.py`: checks exact physical-input identity and original constraints,
  then regenerates the comparison and graph.

```sh
PYTHONPATH=. .venv/bin/python investigations/length_sizing/report.py
PYTHONPATH=. .venv/bin/python investigations/reserve_sizing/trial.py --config results/transient/length_sizing/10.4/selected_config.json --output results/transient/length_sizing/fresh_replay --tight
```

Named seed inputs retain the actual inputs used for their recorded trials;
regenerating a worksheet after its packing refinements is a new initial guess,
not permission to relabel an old trajectory. Published v1.0.1 remains unchanged.
