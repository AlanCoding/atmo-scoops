# Refrigeration levels, finite exchangers and the saved coast

An explicit five-level refrigeration example needs **57.19 GJ** to refrigerate
one saved 3,628 kg product batch, versus **33.11 GJ** in the current
fraction-of-Carnot model. Including the unchanged coast compressors, rack
resistance and separation allowance gives **61.12 versus 37.04 GJ**. This is a
conditional process comparison for #7, **not a new cycle, optimum plant or payoff**.
The original receiver pressure and withdrawal histories are imposed in both rows.

Warmer precooling makes a substantial difference: lifting the entire sensible
and latent duty from the final condensation levels instead needs **86.23 GJ**
for refrigeration alone. Neither that deliberately poor arrangement nor the
five-level example should be used as a universal cryogenic penalty.

## Process boundary

The receiver still feeds its three-block coast compressor. It does not feed a
new propulsion-reserve compressor. The saved valve-connected gaseous propulsion
branch is untouched. Coast compression brings the product stream to 1 bar, with
warm intercooling; the resulting feed temperature is reconstructed from the
saved pressure and gas temperature using the same HEOS isentropic work and
motor/compressor efficiencies as the primary model.

The separator remains an **unresolved interface**, with the existing
0.250 MJ/kg allowance and assumed separate N₂/O₂/Ar streams. This calculation
establishes neither a separation method nor product purity/recovery. These
assumptions cannot be promoted into a demonstrated all-product plant.

After that declared boundary, the temperature levels are:

1. Sensible gas cooling to **200 K**, served by a closed neon circuit.
2. Sensible gas cooling to **130 K**, served by another closed neon circuit.
3. Separate final cooling/condensation branches for nitrogen, oxygen and argon.

The first two circuits can serve the three separate product heat exchangers;
they are not counted three times. There are five refrigerant circuits in this
example, each with compression, warm aftercooling, recuperation and expansion.
Real HEOS enthalpies telescope exactly across the sensible/latent partitions.
No withdrawn product is also credited as a warm returning gas stream.

The returning **neon** supplies each recuperator's cold side. The selected
reference has 98% recuperator effectiveness, 75% compressor and 78% expander
isentropic efficiencies, 95% motor efficiency, and no expander energy recovery.
These are explicit circuit inputs. The earlier
[laboratory comparison](README.md#benchmark-and-model-boundary) supplies context;
it does not validate this five-circuit plant or its hardware mass.
Each of four circuit pressure losses is assumed to be 1% of the 1.05 MPa high
pressure. This assumption is varied below, rather than disguised as measured
scoop performance.

## Cold-side temperature and freezing

A passive exchanger wall lies between its two stream temperatures in this
no-leak, one-dimensional calculation. Keeping the whole cold-fluid path above
the pure product's triple temperature therefore avoids a cold-face freezing
violation in this particular model. It does not establish mixture frost or
contaminant tolerance.

| Product at 1 bar | Saturation temperature, K | Neon enters / leaves load exchanger, K |
|---|---:|---:|
| N₂ | 77.2435 | 72.2435 / 75.2435 |
| O₂ | 90.0621 | 85.0621 / 88.0621 |
| Ar | 87.1777 | 84.8060 / 85.1777 |

The argon branch has only **0.372 K** of allowed refrigerant warming with the
chosen 1 K freezing margin and 2 K approach. Its circulation/power burden is
large per kilogram of argon, although argon is only 1.3% of the product mass.
Changing process pressure, recovery specification or refrigeration topology
could alter that burden. It is not evidence that argon always requires this
arrangement.

For each branch, a scalar pressure root sets the expander outlet temperature.
It is a component state calculation, not repeated simulation of the spacecraft.
Counterflow exchanger conductance follows the actual enthalpy paths:

`UA = integral[dQ / (T_product(Q) - T_neon(Q))]`.

The phase boundary is a sampled integration boundary, not an averaged heat
capacity across condensation. Refrigerant and product traverse exactly the
same heat transfer. Compression, expansion and warm rejection satisfy the
first law; the expelled expander work is rejected as heat in this reference.

## What the saved schedule would demand

The saved receiver goes through its original coast drawdown. At every stored
time, the calculation reconstructs the feed state and evaluates the new
refrigeration load for the **same** withdrawal rate. This is a useful capacity
check, but it is not a solved new drawdown: limiting the plant to its installed
power would leave more gas in the receiver and change the later state history.

| Quantity | Reconstructed result |
|---|---:|
| Product cooling duty, sensible plus latent | 2.032 GJ |
| Refrigeration electricity, saved approximation | 33.108 GJ |
| Refrigeration electricity, five-level example | 57.191 GJ |
| Added warm rejection for the same process duty | 24.083 GJ |
| Peak refrigeration electricity | **27.84 MW** |
| Saved refrigeration rating | **15.64 MW** |
| Required/rated power at peak | **1.781** |
| Time over that rating in this imposed schedule | 2,025 s |
| Product-exchanger UA at the highest sampled duty | 0.108 MW/K |
| Saved condenser-UA input | 0.254 MW/K |
| Neon-recuperator UA at the highest sampled duty | **15.23 MW/K** |

The product condenser and the refrigerator recuperator are different hardware.
The saved condenser-UA allowance can cover the former conductance in this
screen; it cannot also be silently interpreted as the latter. A refrigerator
specific-mass coefficient does not show how these recuperators are packaged,
how pressure loss is achieved, or how they survive startup and repeated dives.
The roughly 15 MW/K requirement is a conductance, **not power or mass**.

There is no revised payoff because the excess electrical duty, warm rejection,
recuperator hardware and altered receiver inventory have not been fed back into
a closed spacecraft cycle. The first two effects alone make a fixed-hardware
replay fail to maintain this prescribed product schedule.

![Saved coast and reconstructed refrigerator demand](product_replay.png)

## Recovery effectiveness is an important hardware trade

At a common **400 K feed and warm aftercooler**, the same five temperature levels
give this comparison. The conductance is summed over all five recuperators and
normalized to **1 kg/s of air product**; it is not the gas-to-refrigerant product
exchanger conductance.

| Recuperator effectiveness | Pressure loss in each circuit component | Electric work, MJ/kg air | Recuperator UA per 1 kg/s air, MW/K |
|---|---:|---:|---:|
| 0.980 | 0% | 11.127 | 8.528 |
| 0.980 | 1% | 13.166 | 8.463 |
| 0.980 | 3% | 17.648 | 8.341 |
| 0.995 | 1% | 7.420 | 33.290 |
| 0.999 | 1% | 5.905 | 149.161 |

Higher effectiveness buys lower work but a much larger conductance requirement.
The near-constant cold-side temperature spans also imply substantial circulating
neon flow. None of those quantities can be optimized independently of passage
geometry, pressure loss, mechanical mass and retained cold inventory. The
0.995/0.999 rows are component targets, not measured performance from the cited
laboratory machine. The existing fraction-of-Carnot approximation might be
attainable with a better process, but this study does not establish its hardware.

## Verification and reproduction

Reconstruction of the original plant ledger differs by **0.127 MJ out of
37,040 MJ** because the saved histories are integrated as samples. The new
warm-rejection increment equals the electric-work increment for unchanged
process states. Halving the warm-state property grid from 5 to 2.5 K changes
specific work by less than 0.004%. Product-exchanger 401/801-point integration
is checked independently, including the condensation knee. Tests also cover
phase margins, impossible argon margins, circuit energy balance and exact heat
partitioning. The entire reconstruction takes about eleven seconds.

```
.venv/bin/python -m investigations.cryogenic_process.replay_products
.venv/bin/python -m investigations.cryogenic_process.product_sensitivity
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.cryogenic_process.product_plot
.venv/bin/python -m pytest -q tests/test_product_train.py
```

The two numerical runners protect existing outputs; use `--output` with a new
path to reproduce them. [Exact states and history provenance](product_replay.json),
[compact curves](product_replay.npz), and [circuit sensitivities](product_sensitivity.json)
are retained. Primary equations and the published reference are unchanged.
Issue #7 remains open for an actual separator, exchanger geometry and mass,
cold-inventory/standby/boiloff accounting, and coupled inventory-controlled
operation with a falling receiver pressure.
