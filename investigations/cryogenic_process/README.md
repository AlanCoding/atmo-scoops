# Coast refrigeration: real states and a finite recuperator

This is a component investigation for #7, not a replacement cycle or new payoff.
The [subsequent product-train reconstruction](PRODUCT_TRAIN.md) adds warmer
precooling levels, phase-safe cold-fluid paths and finite product exchangers
along the saved coast history. It exposes refrigeration power and recuperator
conductance separately from the existing condenser allowance.
The [finite-core sizing](RECUPERATOR.md) gives that recuperator conductance
physical passage dimensions, metal mass, conduction and pressure loss.
The [five-cycle storage balance](STORAGE.md) adds separate liquid/vapor
inventories, displaced-vapor condensation, heat leak and export restoration.
It separates the air-feed compressor from the refrigerator's closed refrigerant
circuit. The latter now has six HEOS neon states, isentropic compressor/expander
efficiencies, finite recuperation, explicit pressure losses, warm rejection and
optional shaft recovery. No internal process or orbit shooting is used.

```mermaid
flowchart LR
  A[Receiver gas] --> B[Coast air compressor]
  B --> C[Cleanup and separation]
  C --> D[Product coolers and condensers]
  D --> E[Separate liquid tanks]
  N1[Warm low-pressure neon] --> N2[Refrigerant compressor]
  N2 --> N3[Warm-loop aftercooler]
  N3 --> N4[Recuperator high side]
  N4 --> N5[Expander]
  N5 --> D
  D --> N6[Recuperator low side]
  N6 --> N1
```

The propulsion branch remains gaseous and valve-fed. There is no extra reserve
compressor in this investigation. The process buffer, if selected, belongs to
the product-processing branch rather than the propulsion reserve.

## Benchmark and model boundary

[Lee et al. (2020), Tables 1–3 and performance results](https://www.mdpi.com/1996-1073/13/19/5089)
describe a neon reverse-Brayton machine: 77 K load, 300 K aftercooler, 1.05/0.495
MPa high/expander-outlet pressures, design recuperator effectiveness 0.98 and
compressor/expander efficiencies 0.75/0.78. Design flow was 0.174 kg/s. Their
design duties were 2.1 kW cold, 31.3 kW compression and 2.7 kW expansion;
**measured cold duty was 1.229 kW**, not the design value. The experiment's cold
start took approximately 5.5 hours. Its 1.5 m diameter × 1.6 m cold box excludes
the complete compressor package. These are laboratory boundaries, not a scoop
mass scaling law.

Our independent circuit at those nominal boundaries gives 2.113 kW cold,
24.862 kW compressor shaft input and 2.945 kW expander output **without** pressure
losses. Applying the design station pressure differences gives 1.914, 30.873 and
2.747 kW respectively. We have not fitted the remaining mismatch away: exact
recuperator balances and warm-end temperatures differ from the published
rounded station specification. The comparison demonstrates why compressor
pressure ratio cannot be inferred from expander pressures alone.

The expander's shaft power is rejected as heat by default. Crediting electrical
recovery subtracts the same amount from electricity and warm rejection; it is
never free cooling. Counterflow pinch and recuperator UA are calculated along
the enthalpy path. Nonpositive cold duty or temperature crossing rejects the
circuit rather than returning a favorable efficiency.

## Numbers relevant to the scoop

For the separate pure N₂/O₂/Ar product branches at 1 bar and a 380 K gas feed,
HEOS gives a weighted **0.506 MJ/kg heat-removal duty** and **1.117 MJ/kg minimum
reversible electric work**, including ideal-mixture separation at 380 K. This
exergy bound does not include receiver-to-process compression, imperfections,
heat leaks or hardware. The explicit reference separation allowance is 0.250
MJ/kg; the ideal-mixture separation portion of this bound is 0.0616 MJ/kg.

At a 72 K refrigerant return and 0.98 recuperator effectiveness, the zero-loss
circuit gives the following *constant-cold-temperature* calculation:

| Warm aftercooler | Refrigeration COP | Electric work to lift the entire 0.506 MJ/kg from this cold level |
|---|---:|---:|
| 300 K | 0.0730 | 6.92 MJ/kg |
| 340 K | 0.0604 | 8.37 MJ/kg |
| 360 K | 0.0552 | 9.17 MJ/kg |
| 400 K | 0.0463 | 10.93 MJ/kg |
| 450 K | 0.0374 | 13.53 MJ/kg |

Real process integration can remove sensible heat at warmer levels. This table
is not a claim that all feed cooling should use the coldest exchanger. The
reference full-cycle coast ledger is **35.316 GJ for 3,627.94 kg product**, or
9.73 MJ/kg, including coast compression and separation. That combined ledger
cannot be compared directly to refrigeration-only efficiency.

This batch occupies **4.167 m³ of liquid** at the separate product states.
Five such batches require 20.834 m³ before ullage, greater than the source's
approximately 20.35 m³ tank input. The model's single-cycle tank acceptance
therefore does not demonstrate five-pass accumulation. Product-storage
scheduling must be explicit when delivery is integrated.

## Interfaces still unresolved by this calculation

Pure-product thermodynamics is not an air-separation column, purity prediction
or demonstrated recovery fraction. Argon's freezing boundary is particularly
close to its boiling point; a uniform cold-metal temperature chosen for nitrogen
is inappropriate for a separate argon branch. Neon expansion also falls near
or below nitrogen's freezing temperature in some cases. Gas-side wall
temperature, staged warming/bypass and frost resistance must be resolved before
turning these refrigerator duties into achievable condenser throughput.
[ASHRAE, Cryogenics, fluid properties and cryogen applications](https://handbook.ashrae.org/Handbooks/R18/SI/R18_Ch47/r18_ch47_si.aspx)
provides the relevant phase-property context. Pure-component freezing points
alone do not determine the freezing behavior of an unseparated mixture.

Recuperation requires a returning **refrigerant** stream. All-product liquid
withdrawal cannot simultaneously credit a nonexistent warm return of all that
product gas. Conversely, holding a cold box through successive dives need not
repeat its initial cooldown every orbit; insulation, retained cold inventory
and standby load pay for that choice. Those inventories, process buffer,
separator, exchanger pressure losses, geometry, and radiator integration remain
in #7. No complete plant mass is inferred from the laboratory cold-box envelope.

## Reproduction

`.venv/bin/python -m investigations.cryogenic_process.run` regenerates
[`results.json`](results.json), including all states, exact source hash and
property-library version. Tests cover circuit energy/entropy, expander recovery,
pressure losses, finite-recuperation failure, and pinch-grid convergence.
The primary model and published reference are unchanged.
