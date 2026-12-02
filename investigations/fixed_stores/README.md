# Fixed aluminum stores with finite coast coolant recovery

**Geometry qualification:** the original 10 mm / 2 m coolant paths below are
homogenized thermal assumptions. The [counted routing and recovery study](ROUTING.md)
now fits 2 mm serpentine tubes to the actual short sheet rows, charges manifolds
and repeats the thermal calculation. Use that study for the current plumbing
comparison; neither prescribed-load calculation itself changes the gas states
or establishes a spacecraft payoff.

The subsequent [coupled first-pass study](COUPLED.md) now connects those stores
to the live gas, valve, battery and plant equations. It conserves and completes
under bounded runtime; its thermal and reserve states are not yet periodic.

The v1.1 concept has a useful physical window: retain thin gas-contact material
for fast heat absorption, then conduct sideways to coolant channels over the much
longer coast. In this screen **0.5 m channel spacing recovers the four downstream
stores**, whereas 1 m leaves three interiors too warm. It does not prove a new
coupled spacecraft or replace the deployed SiC front.

## What is actually simulated

The source is the corrected approximately 365-day reference. Its four downstream
Al inventories and sheet thicknesses are retained. The saved **positive** gas-to-
solid heat histories impose 8.614 GJ in total. Saved negative heat flow back into
the gas is not credited, because a new solid temperature would change that flow.
This is a prescribed-duty component comparison, not a new gas or valve solution.

Thirty enthalpy cells resolve each plate across half the channel spacing, with
symmetry between channels. Gas heat is distributed across the thin sheet; local
leading-edge concentration remains a separate inlet problem. Finite conduction,
tube-wall resistance and an explicit contact conductance connect the first cell
to a finite local coolant/tube inventory. The remote headers and radiator have a
second finite inventory. No space radiation is assigned to the fixed internal
plates, and no heat disappears when the pump is off.

During coast, mass flow transfers actual water enthalpy between those inventories.
Pump work enters the local loop. A two-face radiator rejects heat through finite
liquid film conductance and finite fin efficiency. Its area deploys at the stated
10 m/s screen, and a declared view/bypass controller prevents cooling the loop
below 290 K. This controller needs engineering; a mathematical temperature floor
is not proof of a louver mechanism.

The water properties are real-fluid HEOS/IAPWS at 5 MPa. Water was selected for
this example because the local pump-off fluid becomes too hot for liquid ammonia.
This is a limitation of the filled, stagnant-channel case, not of all ammonia
recovery architectures. The [ammonia protection alternatives](../../docs/V1_1_FIXED_THERMAL_STORES.md#ammonia-channel-protection-during-collection)
retain heat in the fins while testing local protective circulation, controlled
fluid removal, or a vapor-receiving accumulator. None has yet replaced this run.
All evaluated cases remain above freezing and below saturation. A separate
expansion-accumulator calculation charges finite containment; hot water is not
assumed to remain at fixed pressure inside a perfectly rigid filled tube.

## Physical dimensions and burdens

These are explicit **screening choices**, not qualified flight hardware:

- 10 mm outer-diameter stainless channels, 0.5 mm walls, 2 m parallel path length.
  Channel spacing is varied independently of the original gas-sheet clearance.
- 0.3 m/s nominal cold-water speed in each path. Header diameters follow total flow
  at 2 m/s; each circuit includes 80 m total header path and an explicit minor-loss
  coefficient of 10. Pressure loss is calculated, not prescribed as a constant.
- 100 MPa allowable-stress screen; tube hoop stress is 50 MPa at nominal pressure.
  Temperature-dependent alloy allowables, joining and cycle fatigue remain open.
- Four radiators, initially 2,500 m² physical area each, with 4 mm coolant tubes on
  50 mm pitch, finite film and fin losses. The panel/structure allowance is 5 kg/m²,
  plus 0.5 kg/m² for deployment/control. This is a mass scenario, not a measured
  repeatedly folding assembly. Internal fixed-store supports add 10% of solid and
  tube mass; pumps use 20 kg per circuit plus peak input/100 W/kg.

The liquid-film calculation deliberately uses the laminar Nu=3.66 level as a
low-performance scenario even where the flow Reynolds number is higher. It does
not claim that this is an accurate all-Re correlation. Hydraulic laminar and
smooth-pipe turbulent limits have a declared smooth transition from Re 2,000 to
4,000; that interpolation is an uncertainty model. No step change in heat transfer
is introduced when the changing water viscosity crosses a threshold.

## What controls the result

| Channel spacing; total radiator area | Final hottest solid, racks 2 / 3 / 4 / 5, K | Added dry hardware, t | Water, t | Pump energy, GJ |
|---|---|---:|---:|---:|
| 0.25 m; 10,000 m² | 298.74 / 290.06 / 290.03 / 290.08 | 106.95 | 43.73 | 1.179 |
| **0.5 m; 10,000 m²** | **297.33 / 290.29 / 290.27 / 290.14** | **83.71** | **22.83** | **0.231** |
| 1 m; 10,000 m² | 329.30 / 312.57 / 308.42 / 298.63 | 72.87 | 12.38 | 0.068 |
| 0.5 m; 5,000 m² | 322.82 / 292.18 / 290.75 / 290.43 | 57.17 | 21.87 | 0.568 |
| 0.5 m; 20,000 m² | 290.51 / 290.16 / 290.22 / 290.11 | 138.41 | 24.76 | 0.124 |

Dry values are added channels, headers, panels, supports, mechanisms and pumps;
the original solid mass remains. They exclude the separately reported expansion
vessel and do not subtract old deployment mechanisms. In the 0.5 m / 10,000 m²
case the spherical accumulator **lower bound** adds 2.34 t, with approximately
3.46 m³ initial gas volume across the four circuits. Its 10% pressure excursion
and gas compression work are reported separately from the constant-pressure
thermal approximation. A diaphragm, real tank shape and qualification add more.

At 0.5 m spacing the channels displace 3.68 m³ of gas; external header envelopes
occupy another 19.73 m³ before clearance. Those are real volumes to subtract from
storage/packing in a coupled design. They are not yet allocated in the spacecraft
scale drawing. The tube footprint covers roughly 2% of sheet width; the new
support/header/gas-flow obstruction must be included before granting unchanged
capture. No unmodeled high-pressure hatch mass is removed for free.

The hottest Al bank's half-thickness diffusion time is approximately **0.004 s**;
its half-channel-spacing diffusion time is approximately **1,100 s**. Thus a sheet
can absorb through its thickness during a minute-long pass while needing a large
fraction of the coast to recover sideways. With 1 m channel spacing that second
time grows by four. Even an ideal permanently 290 K channel leaves the center of
a uniformly 490 K slab at **311.2 K after 4,500 s** for alpha=5.6e-5 m²/s. More
radiator area cannot erase a conduction distance inside the solid.

Narrower spacing is not free: it adds pipes, liquid, headers and pumping. In this
fixed-flow family, more radiator area also adds parallel fluid paths and lowers
hydraulic power. This is why radiator area affects both heat rejection and pump
energy. These are not a global optimization or a calibrated spacecraft optimum.

## Important transient and release limits

The local water heats while the pump is off. At startup the first downstream
circuit initially connects fluid about **156 K hotter** than its remote loop.
The finite inventories absorb that transient; it is not an infinite cold sink.
Thermal shock, valve ramping, water hammer, expansion and actual manifold mixing
need attention before using a step command. Pump-off Nu=2 is a radial-conduction
screen, not a resolved stagnant-fluid or buoyancy calculation.

The nominal 0.5 m case ends below the original solid starting temperatures, but
its coolant inventories do not all return to their initial 290 K. Consequently
this is **recovery opportunity, not periodic closure**. A real controller must
set the next solid and coolant state together. The receiver also exchanges gas
with the valve reserve; changing its cooling can change feed and collection.
Those coupled effects are not represented by the prescribed heat history.

No new payoff is credited. The front SiC deployment remains; fixed downstream
stores could remove only the explicitly charged downstream extraction hardware.
Radiator stowage, pipe supports, pressure penetrations, cyclic life, gas-side loss,
additional power equipment and coupled state closure still gate v1.1 release.
Issue #15 therefore remains open for integration; this is its spatial/thermal
component milestone. The subsequent recurrence test below resolves the earlier
uncertainty about whether these particular finite coolant inventories accumulate
heat indefinitely under the prescribed load.

## Repeated pulses without thermal resets

Eight externally propagated cycles now carry every spatial solid enthalpy cell,
the local coolant/tube inventory and the remote coolant/header/panel inventory.
Only the cumulative diagnostic ledgers restart. Each call integrates one cycle;
the sequence is explicit, with no hidden convergence loop in a design evaluation.
The gas-side forcing remains the same saved positive heat history every cycle.

| Rack | Recurrent mean solid start/end, K | Peak solid, K | Local coolant start/end, K | Remote coolant start/end, K |
|---|---:|---:|---:|---:|
| 2 | 295.1603 | 475.1645 | 290.5818 | 290.1685 |
| 3 | 290.1999 | 430.1025 | 290.0356 | 290.0055 |
| 4 | 290.1911 | 390.7523 | 290.0325 | 290.0035 |
| 5 | 290.0927 | 332.2646 | 290.0352 | 290.0069 |

The circuit approaches a repeatable thermal state rather than exactly the
arbitrary original 290 K fluid initialization. In cycle 8, **8.6140 GJ** enters
from the prescribed gas load, **0.23168 GJ** from pumps, and **8.84568 GJ** leaves
through the radiators. The total stored-energy drift is −80 J; the largest single
cell/inventory drift is 12.4 J. All water phase/property screens pass. These are
numerical recurrence residuals, not a claim of hardware accuracy to joules.

Doubling the solid resolution from 30 to 60 cells and tightening relative
tolerance from 2e-7 to 2e-9 changes peak temperature by at most **0.0148 K** and
the final mean by 0.0018 K. The balance audit is below 5.3e-11 MJ. This confirms
the implemented conduction/recovery calculation. Below 298 K the retained
aluminum heat-capacity model holds its 298 K value; this small extrapolation and
the assumed coating, contact and flow coefficients remain physical uncertainties.

The hardware and coolant masses are unchanged from the 0.5 m-spacing comparison.
Sizing expansion containment across both startup and recurrent histories gives
the same approximately 2.34 t spherical-vessel lower bound. The startup loop
temperature mismatch and unqualified deployment/louver mechanisms remain.
Most importantly, colder stores would change gas heat transfer, receiver density
and compressor flow in a coupled run. **No spacecraft payoff follows from this
prescribed-load recurrence**, and no extraction mass is removed here.

![Repeated finite-inventory recovery](repeated_recovery.png)

```
.venv/bin/python -m investigations.fixed_stores.repeated --output results/transient/fixed_stores/repeated/n30
.venv/bin/python -m investigations.fixed_stores.repeated --nodes 60 --rtol 2e-9 --output results/transient/fixed_stores/repeated/n60_tight
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.fixed_stores.repeated_report
```

Use fresh output directories for replay. [The recurrence register](repeated_results.json)
records both summary hashes, source identity, phase checks and all four balances.

## Evidence and reproduction

- [IAPWS-95](https://iapws.org/technical-guidance/release/IAPWS-95) defines the real
  water thermodynamic formulation; [NIST's database description](https://www.nist.gov/srd/nist-standard-reference-database-10)
  identifies the corresponding viscosity/conductivity formulations.
- [NASA fluid-loop thermal-control guidance](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/)
  supports the pump/exchanger/radiator/accumulator architecture, not this scale or
  cycle life.
- [NASA's NEP mass-model study](https://ntrs.nasa.gov/api/citations/20220002034/downloads/Mass%20Modeling%20of%20NEP%20Power%20Conversion%20Concepts%20for%20Human%20Mars%20Exploration%2020220325.pdf)
  separately charges fluid, panels, truss, pump and accumulator. Its 1.6 kg/m² truss
  estimate supplies a structural comparison; its liquid-metal pump coefficient is
  not transferred to this water loop. The 5 kg/m² scenario here remains an input.

```sh
.venv/bin/python -m investigations.fixed_stores.run
.venv/bin/python -m investigations.fixed_stores.run --pitch 1
.venv/bin/python -m investigations.fixed_stores.run --nodes 60
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.fixed_stores.report
.venv/bin/python -m pytest -q tests/test_fixed_stores.py
```

Use `--output-root` for replays; completed cases are retained. The report also
requires 0.25 m spacing and half/double radiator-area runs. [Results](results.json)
include exact inputs, source digest, component masses and phase/property screens.
[The figure](recovery.png) shows spatial gradients and finite coolant recovery.
Doubling the solid grid changes final hottest temperature by at most 0.00061 K.
All thermal energy residuals are below 3e-11 MJ. These verify the implemented
balance and spatial resolution, not material life or the approximated flow field.
