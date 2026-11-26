# Five-cycle liquid storage with finite vapor inventory

The [capacity-limited 5-bar processing example](DRAWDOWN.md) produces
3,625.90 kg of new, separately condensed N₂/O₂/Ar per orbit. Repeating that
saved feed five times produces **18,129.50 kg** over **8.84 hours**. Allowing
10% final ullage and a 1% initial liquid heel requires **23.52 m³ of tank
internal volume**, compared with the retained **20.35 m³** input. The increase
is 3.18 m³, or 15.6%. This is a storage calculation on prescribed production;
it does not rerun the trajectory with accumulated product or claim delivery
to another orbit.

The important accounting detail is that **removing ambient heat is not the
same as preventing venting during fill**. Incoming liquid displaces cold
vapor. A rigid tank held at saturation pressure must vent that vapor or pay
to condense it. After liquid export, the tank also needs replacement vapor
to return to its starting state. This calculation counts both phases and
restores them explicitly rather than spending an unreported initial preload.

![Five-cycle storage inventories](storage_results.png)

## Tank boundaries and geometry

Each species has a separate pure-product tank at **1 bar absolute**. Feed
and export are saturated liquid at that pressure, matching the endpoint of
the pressure/process investigation. HEOS supplies both phase densities,
enthalpies and internal energies. The initial liquid heel and vapor are
carried inventory, never new product. Phase equilibrium and good mixing are
assumptions; these equations do not demonstrate microgravity liquid
acquisition, stratification control, plumbing, transfer hardware or slosh.

For a packaging illustration, split each species' volume into spherical
modules with **no more than 2 m internal diameter**. This keeps individual
volumes smaller than the annular equipment region's radial depth; it is not
a collision-checked installation. Wall, insulation, jacket, supports and
service clearances enlarge these dimensions. No new tank dry-mass credit is
taken against the existing 6.10 t allowance.

| Product | Temperature, K | Liquid/vapor density, kg/m³ | Internal volume, m³ | Modules | Internal diameter, m | Initial liquid / vapor, kg |
|---|---:|---:|---:|---:|---:|---:|
| N₂ | 77.2435 | 806.59 / 4.556 | 19.176 | 5 | 1.942 | 154.67 / 86.50 |
| O₂ | 90.0621 | 1,141.80 / 4.413 | 4.155 | 1 | 1.995 | 47.44 / 18.15 |
| Ar | 87.1777 | 1,396.16 / 5.704 | 0.190 | 1 | 0.714 | 2.66 / 1.08 |

These seven modules have **73.34 m² of internal surface**. All scenarios
use the same tank geometry. Volume is sized for the zero-vent case, whose
liquid inventory temporarily includes some condensed initial vapor. Export
restores that vapor, so the temporary increase is not credited as product.

## Finite-volume equations

For each pure species let `r = rho_vapor/rho_liquid`, `L = h_vapor − h_liquid`,
`B(t)` be cumulative incoming liquid, and `Q(t)` cumulative ambient heat.
Rigid-volume saturation imposes:

\[
 m_v=\rho_v(V-m_l/\rho_l),\qquad
 U=m_lu_l+m_vu_v.
\]

Three controllers have exact inventory solutions:

| Controller | Liquid increase above initial heel | Vented vapor | Heat removed by refrigerator |
|---|---|---|---|
| Passive pressure-regulated vent | `B − Q/L` | `r B + (1−r) Q/L` | zero |
| Remove ambient heat, vent displaced vapor | `B` | `r B` | `Q` |
| Refrigerate and retain all incoming mass | `B/(1−r)` | zero | `Q + r B L/(1−r)` |

The energy check is **internal energy**, with inlet/outlet **enthalpy**:

\[
 U(t)-U(0)=B h_l-M_{vent}h_v+Q-Q_{cold}.
\]

At final export, if the accumulated liquid increase is `Δm_l`, restoring both
initial inventories gives exported new liquid `(1−r) Δm_l`. Vapor replacement
requires heat `r Δm_l L` to evaporate the remainder. This heat can come from
existing warm equipment through a controlled exchanger; it need not be
resistance-heater electricity. It is nevertheless an explicit transfer duty.
The full fill/export balances return the tank mass and energy to their initial
values. Transfer takes a finite, presently unspecified time, and its pumps,
connections and vehicle motion remain outside this isolated calculation.

An independent check is available in
[Shu, Fast and Hart, Fermilab FN-423 (1985), p. 3](https://lss.fnal.gov/archive/test-fn/0000/fermilab-fn-0423.pdf):
their nitrogen boiloff measurements identify a **1.0058 correction** between
vented mass and liquid evaporation. The saturation-density formula above gives
`1/(1−r) ≈ 1.0057` near atmospheric pressure. This small effect is often
negligible in calorimetry, but explicitly accounting for it avoids confusing
displaced startup vapor with newly manufactured liquid.

## Heat-leak scenarios and results

The same Fermilab experiment measured about **0.52–0.64 W/m²** through 30-layer
MLI, with the hot box near 277 K and the cold surface near 77 K in high vacuum.
It also showed that blanket gaps cause a greater penalty than their exposed
area alone suggests. This is a ground thermal-vacuum benchmark, not a proven
scoop insulation heat flux. We use **0.5, 5 and 10 W/m²** as scenarios and
add **100 W total support/penetration heat**, distributed by module count.
The two larger values are sensitivities, not established worst-case bounds
at the spacecraft's warmer, time-varying environment.

For the **5 W/m²** case, total incoming heat is 466.7 W. Refrigeration uses
the finite 400 K warm-boundary, phase-safe cold branches from the process
study: N₂/O₂/Ar COPs **0.02719 / 0.03256 / 0.005636**. Argon's narrow
freeze-safe interval is expensive in this particular circuit family. These
fixed warm-boundary COPs are declared component conditions, not a replay of
every changing radiator temperature.

| Five-orbit storage policy | Exported liquid, kg | Vented gas, kg | Refrigeration electricity, GJ | Heat for replacement vapor during export, MJ |
|---|---:|---:|---:|---:|
| Passive pressure-regulated vent | 17,960.82 | 168.67 | 0 | 18.95 |
| Remove ambient heat only | 18,034.95 | 94.54 | 0.631 | 19.03 |
| Refrigerate with no venting | 18,129.50 | 0 | 1.335 | 19.13 |

The passive policy loses **0.9304%** of new product over this five-cycle
holding interval. Removing ambient heat alone still loses **0.5215%** through
vapor displacement. The no-vent controller preserves all new mass within
these saturation/transfer assumptions; its energy cost includes condensation
of displaced vapor. Useful vented gas could instead feed propulsion, but that
would require a species/pressure/timing connection to the reserve. No such
recovery, or propellant displacement credit, is taken here.

| Blanket scenario, W/m² | Total cold heat leak, W | Passive vented mass, kg | No-vent refrigeration electricity, GJ |
|---:|---:|---:|---:|
| 0.5 | 136.7 | 116.60 | 0.928 |
| 5 | 466.7 | 168.67 | 1.335 |
| 10 | 833.4 | 226.54 | 1.788 |

This is **not an entirely new power charge**. The primary model already pays
for a generic **1,000 W cold holding load** using `holdP` and sends both that
load and its electricity to the warm balance. Integrating the saved warm
history gives approximately **0.997 GJ over these five cycles** for the existing
holding allowance. A future finite-storage implementation must **replace**
that allowance, not add another complete load. The nominal no-vent screen is
0.339 GJ higher over five cycles, approximately 67.7 MJ per orbit; this is a
component comparison, not a recalculated optimized payoff.

## What this resolves and leaves separate

The saved evidence now distinguishes liquid volume, vapor volume, startup
inventory, new product, heat-leak boiloff, displaced vapor, refrigeration and
export restoration. The current 20.35 m³ input is insufficient for the stated
five-batch, 10%-ullage policy; an internal-volume allowance of at least 23.52 m³
is indicated by this particular production case. Applying the existing 20%
packaging allowance would change its package from 24.41 to about 28.23 m³,
before a real tank layout replaces that allowance.

No separator performance or product-purity credit is inferred from pure-fluid
properties. Accumulation is driven by five identical saved feeds, so it does
not test trajectory changes from retained product or availability of export
opportunities. Structural mass, insulation/jacket installation, microgravity
acquisition, mixing and transfer duration still need explicit component designs.
The cold holding calculation also does not pay for initial factory/commissioning
cooldown a second time on every orbit.

Tests check mass and energy through fill **and** export for every species,
the independent nitrogen boiloff correction, zero-heat limits, no-vent
preload restoration, common-volume limits, modular geometry and invalid
inventory states. Maximum saved mass and energy residuals are below
3×10⁻¹² kg and 9×10⁻⁶ J per tank. The balances are closed-form under their
stated saturation conditions; no time-step or cycle-closure iteration is hidden.

```bash
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.cryogenic_process.storage_report --output /tmp/storage-check.json
.venv/bin/python -m pytest tests/test_cryogenic_storage.py -q
```

The report preserves hashes of the saved production history, input configuration,
code and generated curves. This storage milestone belongs to
[#7](https://github.com/AlanCoding/atmo-scoops/issues/7). Published v1.0.1,
primary equations, propulsion reserve and accepted payoff remain unchanged.
