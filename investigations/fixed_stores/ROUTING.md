# Fitting coolant paths inside the actual plate racks

The fixed-store thermal calculation now has a counted plumbing alternative.
**Two-millimetre tubes can follow the short sheet rows**, with explicit return
bends, face manifolds and perimeter trunks. At the same prescribed heat load,
the four downstream stores approach a repeatable state with about **67 t of
added dry hardware and 5 t of water**. Faster coolant improves recovery but
raises those figures to about **74 t and 12 t**. These are component estimates,
including stated allowances—not a new spacecraft payoff or a qualified assembly.

The front SiC rack remains outside this comparison. Original aluminum mass is
retained, and no extraction mechanism or pressure hatch is removed for credit.
The separate [coupled first-pass calculation](COUPLED.md) now tests live gas
feedback; it is conserved but not yet periodic.

## The geometry correction

The [earlier thermal screen](README.md) assigned 2 m parallel coolant paths and
10 mm outer-diameter tubes to a homogenized sheet inventory. It did not route
those paths through the actual racks. Each downstream rack has four serial gas
rows, and an individual sheet row is only **24–56 mm deep along the gas flow**.
A 2 m straight coolant path therefore cannot simply be drawn along that sheet.
The earlier heat-recovery result remains a conditional thermal calculation;
its plumbing was not an installed design.

One possible alternative is a crossflow tube spanning the sheet's entire chord.
One such tube per short row would require about **8.9–20.8 times** the previous
homogenized tube length, depending on bank. That is not the only alternative.
Here coolant instead follows a short axial leg, turns onto the adjacent plate,
and repeats. The tube is a continuous serpentine; only its two ends connect to
manifolds. Multiple spines repeat across the transverse direction at 0.5 m pitch.
This pitch is distinct from the 16–21 mm **gas-sheet pitch**.

The selected tube is **2 mm OD, 0.2 mm wall, 1.6 mm ID**. A return bend has
centerline radius half the gas-sheet pitch. That gives 4.0–5.3 tube diameters,
above a declared three-diameter bend screen. A 10 mm tube fails that particular
adjacent-plate route; this does not rule out every possible 10 mm layout.

Odd leg counts put inlet and outlet on opposite axial faces. The code enumerates
actual plate levels and circular chords, groups them into paths no longer than
2 m, and counts the shorter edge paths. Short paths need balancing restrictions;
the hydraulic screen charges the longest path to every circuit. Joint and
balancing-device mass is **not established**, and is not hidden in a claimed
measured component mass.

| Rack | Individual axial leg, mm | Typical legs per circuit | Parallel circuits | Total tube, km | Rack plus routing depth, m |
|---|---:|---:|---:|---:|---:|
| 2 | 56.10 | 23 | 15,681 | 28.43 | 0.360 |
| 3 | 28.75 | 35 | 9,319 | 17.75 | 0.248 |
| 4 | 24.01 | 35 | 7,763 | 14.94 | 0.241 |
| 5 | 54.51 | 23 | 9,245 | 17.73 | 0.364 |

These are **rack depths**, not whole chamber or spacecraft depths. Per-row
service spacing grows from 5 mm to approximately 33–37 mm. Across all four
banks this adds **0.500 m of axial span** if the other allocations stay fixed.
Gas volume and receiver length must respond in a coupled hardware compilation;
these numbers are not yet transplanted into the publication scale drawing.

There are **42,008 parallel circuits and 84,016 endpoints**. The tubes themselves
weigh only 0.713 t in this route, while their counted grids and trunks weigh
3.174 t. Manufacturing and leak reliability are consequently significant
engineering questions even though the bulk mass is small.

## Hydraulic and containment accounting

Each axial face has a grid of manifold lines connected to a perimeter trunk.
Manifolds are sized at 2 m/s nominal cold-water speed. Both supply and return
are charged; the full branch flow is conservatively applied over each maximum
path even though actual withdrawal is distributed. This is a pressure-loss
screen, not a solved manifold-network flow distribution.

At 0.3 m/s tube speed, the per-bank flow is **9.47, 5.63, 4.69 and 5.58 kg/s**.
Peak loop pressure drops are about **0.84, 1.21, 1.36 and 0.99 MPa**, with
peak electric pump powers **11.4, 9.7, 9.1 and 7.9 kW**. Manifold losses dominate
the short coolant legs. The declared minor-loss screens are K=1 per return bend
and K=10 for other manifold features; neither is a measured coefficient for
this geometry. Straight-pipe friction uses the existing Poiseuille/smooth-pipe
calculation, including its explicitly unqualified transition interpolation.

Water properties remain HEOS/IAPWS at 5 MPa. The loop's nominal high side is
5 MPa, and a conservative low side is `5 MPa − maximum loop drop`. The hottest
fluid is checked against saturation at that lower pressure, not given the
nominal pressure's boiling margin everywhere. The smallest margin is about
**34 K**. This is a phase screen; a distributed variable-pressure fluid solution
and water-hammer loads remain unresolved.

Containment is screened at **5.5 MPa**, including the expansion accumulator's
10% excursion. The manifold wall calculation uses the outer-diameter hoop
screen and a 100 MPa allowable input. Temperature-dependent alloy allowables,
joints and fatigue still need qualification. The accumulator adds about
**0.41 t** to the slow-flow case, plus 34 kg of nitrogen working inventory.
Its spherical-vessel calculation is a lower bound, not a diaphragm design.

Each face grid occupies roughly **0.8–1.1% of frontal area**, before trunks,
supports or local junctions. Serial faces must not be added as though all were
one projected obstruction; each can still cause a separate gas loss. No new
gas-side pressure loss or collision-free installation is credited here.

## Thermal result with the routed inventory

The same 8.614 GJ positive gas-heat pulse is imposed on the retained solid mass.
The model resolves lateral solid conduction to the coolant spine and carries
finite tube/return and manifold/radiator enthalpies. Only the axial tube lengths
contact the sheets; return bends do not invent more solid heat-transfer area.
Pump heat enters the coolant. Four 2,500 m² radiators retain finite film/fin
resistance, deployment time and the 290 K radiation-control floor.

| Nominal tube speed | Added dry hardware including accumulator | Water | Pump energy/orbit | Recurrent starting mean, racks 2 / 3 / 4 / 5 |
|---|---:|---:|---:|---|
| 0.3 m/s | 67.04 t | 5.03 t | 0.159 GJ | 305.58 / 294.17 / 294.17 / 292.98 K |
| 1.0 m/s | 74.16 t | 11.91 t | 0.284 GJ | 297.30 / 291.14 / 291.21 / 290.71 K |

The faster case sizes larger manifolds to keep their nominal speed at 2 m/s;
it is not a free increase in flow through unchanged plumbing. Both cases include
the previously declared panel, support, mechanism and pump mass allowances.
They exclude the original solid mass, which remains installed, and unqualified
joint/balancing hardware. They do not subtract old extraction hardware.

For the slow case, recurrent peak solid temperatures are **493.14 / 439.66 /
398.65 / 337.08 K**. The corresponding fast case is approximately **485.63 /
436.88 / 395.88 / 334.88 K**. Less carried coolant changes hot-pass thermal
inertia as well as coast flow, so the old homogenized result cannot simply be
retained while granting the smaller plumbing mass.

Eight external component cycles carry every solid cell and both fluid
inventories. At 60 cells and tighter integration tolerance, the eighth slow
cycle absorbs **8.613997 GJ** from gas and **0.158634 GJ** from pumps and radiates
**8.772631 GJ**, leaving about 174 J net stored-energy drift. The largest state
drift is 3.1 J. A 30-to-60-cell refinement changes the final mean by at most
0.0033 K and the peak by 0.0009 K. These are numerical checks, not physical
accuracy claims to those decimal places.

![Routed coolant recovery](routed_recovery.png)

Two mixed coolant inventories do not resolve every circuit's axial temperature
or the startup mixing front. Nu=3.66 remains the declared low-performance
forced-film scenario, with Nu=2 for stationary-fluid conduction; it is not an
all-Re validation. The input heat still comes from the saved gas cycle, so the
new temperatures have **not** changed compressor inlet states, receiver density,
valve timing or captured mass. That coupled comparison is the remaining #15
integration gate, alongside packaging and gas loss. No numerical release or
spacecraft payoff follows from this component result.

## Reproduction

```sh
.venv/bin/python -m investigations.fixed_stores.routed_run --output results/transient/fixed_stores/routed/rated/n30
.venv/bin/python -m investigations.fixed_stores.routed_run --nodes 60 --rtol 2e-9 --output results/transient/fixed_stores/routed/rated/n60_tight
.venv/bin/python -m investigations.fixed_stores.routed_run --speed 1 --output results/transient/fixed_stores/routed/rated/speed1
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.fixed_stores.routed_report
.venv/bin/python -m pytest -q tests/test_fixed_store_routing.py
```

Completed runs refuse overwrite; choose fresh output paths for additional work.
The [curated register](routed_results.json) retains source/code hashes, route
counts, hydraulic curves, geometry, initial/final states and energy balances.
Raw component histories are ignored. The previous routing trial's nominal-only
wall rating was corrected before selecting this evidence; it remains local.

Water-property and thermal-loop references are annotated in the
[component dossier](../../modeling/liquid_cooling/README.md) and
[earlier fixed-store investigation](README.md#evidence-and-reproduction).
The bend, joint, contact, allowable and support choices above are declared
design screens, not literature-derived spacecraft qualification.
