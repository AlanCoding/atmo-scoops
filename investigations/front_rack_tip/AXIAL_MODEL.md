# First-edge temperature from a conservative axial solid model

Issue #25 is completed as an **offline sensitivity model**. The incoming edge
heat flux is not identified, so these are conditional temperatures, not a
qualified flight prediction. The accepted v1.0.1 design and the 279.04-day
exploratory cycle are unchanged.

## What is calculated

The saved cycle supplies the first rack's bulk temperature history, geometry and
incident kinetic-energy flux. The first of four staggered rows is discretized
along its 0.88155 m flow length. The other three rows retain a single enthalpy
inventory. The plates are 1.4318 mm thick; the first exposed cut edges total
33.306 m². The whole SiC inventory is 376.993 tonnes.

For each finite-volume cell, the implicit equation is

`m_i [h(T_new)-h(T_old)] = m_i Δh_bulk - (m_i/M) E_edge + δ_i0 E_edge + Δt k A_edge Δ²T/Δx`.

The other rows receive the same uniform enthalpy increment and proportional heat
debit. Therefore the sum over all solid inventories is exactly `M Δh_bulk`.
The additional concentration at the front is paid for by less heating elsewhere;
no incoming kinetic energy is added a second time. The rear boundary is insulated.
Surface temperature uses the half-cell conductive extrapolation. Heat capacity
uses both alpha-SiC [NIST Shomate intervals](https://webbook.nist.gov/cgi/cbook.cgi?ID=C409212&Table=on&Type=JANAFS),
298–1000 and 1000–4000 K, joined with continuous enthalpy. Below 298 K the
calculation uses constant cp(298 K). A caloric fit is not a survival limit.

The imposed concentration is `q_edge = f (rho v³ / 2)` over the projected cut-edge
area. Each time step caps its energy at the positive heat actually gained by the
whole rack. The factor f represents unresolved shock shielding, incidence,
accommodation and chemical energy deposition collectively. It is **not** an
optimizer variable and is not a fitted probability or a universal upper bound.
The saved net heat can hide simultaneous heating and cooling; this construction
cannot bound every possible local flux. In particular, catalytic recombination
cannot be added independently without taking the same energy out of the gas
budget. It needs a reacting-inlet boundary calculation.

The interval is −300 to +600 s, before the rack deploys at +720 s. Stowed net
heating/cooling remains prescribed by the saved history. This isolates axial
localization; it does not recompute broad-face gas transfer, radiation or gas
feedback using the nonuniform solid temperature. It should not be fed directly
into an expanded optimization as though it were an identified inlet model.

## Results and uncertainty

| Deposition factor f | Peak edge K | Peak saved bulk K |
|---:|---:|---:|
| 0 | 865.1 | 865.1 |
| 0.01 | 874.4 | 865.1 |
| 0.03 | 895.9 | 865.1 |
| 0.10 | 985.0 | 865.1 |
| 0.30 | 1287.3 | 865.1 |
| 1.00 | 2400.0 | 865.1 |

These scenarios span strongly shielded through exposed cut-edge deposition.
They do not assign a particular shock geometry to a particular factor. At f=0.1,
changing conductivity from 20 to 40 to 80 W/(m K) changes the edge peak from
1045.0 to 985.0 to 945.0 K. This uncertainty matters more than discretization.

The free-stream mean-free-path screen at peak supply gives 9.71 mm, or Kn=13.56
using the half plate thickness. A continuum blunt-edge correlation cannot be
justified from the *craft's* diameter. Local post-shock density and collision
length could be quite different; this calculation has not resolved them.

![Saved bulk and conditional edge temperatures](axial.png)

## Numerical verification and reproduction

The constant-flux semi-infinite conduction benchmark agrees within 0.5%.
At f=0.1, (nodes, time step) = (128,1 s), (256,0.5 s), (512,0.25 s) and
(1024,0.125 s) give 984.752, 984.915, 984.937 and 984.934 K. The final refinement
changes the peak by 0.004 K. Whole-rack energy imbalance stays below 0.001 J.
Zero concentration reproduces the saved bulk history exactly.

Run from the repository root:

```sh
PYTHONPATH=. MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python investigations/front_rack_tip/run_axial.py
.venv/bin/python -m pytest -q tests/test_axial_tip.py
```

The generator saves [scalar evidence](axial_summary.json),
[full histories](axial_results.json.gz) and the figure. The input is
`results/transient/reduced_optimization/dynamic_skin_closed/replay.json.gz`.
The [earlier analytical screen](README.md) explains the diffusion time scales.
The independent solid calculation is complete; identification of its gas-side
boundary and reusable lifetime remains in [#9](https://github.com/AlanCoding/atmo-scoops/issues/9).
