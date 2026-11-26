# First coupled fixed-store cycle

The routed downstream coolers now exchange heat with the **live gas volumes**.
Gas pressure, compressor work, valve transfer and liquid production respond to
their temperatures; the saved heat pulse is no longer imposed. The first pass
finishes, captures **99.9806%** of the incident gas, and conserves species and
energy. It does **not** return every thermal and reserve state to its initial
value, so it is not an accepted periodic design or a v1.1 payoff release.

The comparator is the corrected, compressor-resized **355.878-day development
case**, with its declared capability assumptions. The published v1.0.1 result
is unchanged. Both cases use the same perigee/apogee, main compressor ratings,
thruster settings, collection law and cryogenic duty model. The newer finite
cryogenic-process studies are not silently combined with this experiment.

## What is integrated

The four aluminum racks keep their original solid mass, gas-sheet geometry and
heat-transfer approximation. Each gains the [counted coolant circuit](ROUTING.md)
and lateral solid-conduction states. The front SiC rack retains its original
deployment and direct-radiation behavior. Downstream fixed racks have **zero
deployed-surface radiation exposure** throughout the new cycle.

Gas-to-rack heat enters the two systems with opposite signs. Solid-to-coolant
heat has an equally explicit recipient. The normal electrical allocator pays
coolant pump power from the shared solar/battery/bus system, and pump heat enters
the coolant. The finite remote fluid/panel inventory radiates during coast.
No ideal cold sink or uncharged pump is introduced.

The [thermal interface](../../modeling/primary/THERMAL_PORTS.md) keeps total rack
energy in the original spacecraft states and stores only `n−1` additional solid
cell coordinates. The last cell follows by subtraction. Thus spatial resolution
does not duplicate the metal's energy. Both coolant inventories are additional
energy and must be carried explicitly into a later pass. Uniform gas heating
across the lateral cells remains a reduced assumption; this is not a resolved
gas passage or an answer to the separate front-rack thermal-wave problem.

## Hardware and occupied volume

This comparison retains all original extraction machinery. It adds channels,
manifolds, supports, pumps, four 2,500 m² coolant radiators, and expansion vessels.
Permanent water and accumulator gas count toward the craft mass used in the
diagnostic ratio; they are not new product or consumable thrust propellant.

Unlike the earlier after-the-fact accumulator lower bound, installed containment
is sized **before** the cycle using declared 500 K local and 400 K remote fluid
limits. Pump ratings cover the declared property envelope. These are sizing
inputs; the trajectory must remain within them. Nominal fluid pressure is 5 MPa
and containment rating is 5.5 MPa, including accumulator excursion.

| Quantity | Deployed-sheet development reference | Fixed downstream stores |
|---|---:|---:|
| Total craft mass used in payoff convention | 17,538.06 t | 17,632.35 t |
| Added cooler hardware, before system margin | — | 70.28 t |
| Added permanent water/accumulator-gas inventory | — | 5.33 t |
| Main receiver internal radius | 13.03275 m | 13.00019 m |
| Main receiver free gas volume | 86,558.90 m³ | 85,930.21 m³ |
| Valve-reserve geometry | Unchanged | Unchanged |

The net **94.29 t** craft increase also includes the existing system margin and
the recalculated pressure-vessel mass. The first three downstream rack regions
add **0.369 m** ahead of the receiver. The fifth rack's routing occupies space
inside the receiver. Each chamber loses the counted tube/manifold material and
coolant displacement. Panel packages, accumulators and remote machinery narrow
the main receiver's bore through a separate algebraic package calculation;
the 125 m reserve is not used as free packing space.

This closes an algebraic volume register, not a collision-qualified installation.
Gas-side manifold loss, pressure penetrations, joints, local supports and fatigue
are still unqualified. The old mechanism mass is not removed merely because its
deployment is disabled. These distinctions prevent a premature mass-saving claim.

## First-pass response and the state mismatch

| Quantity | Deployed sheets | Fixed stores, 8 solid cells per rack |
|---|---:|---:|
| New liquid after the pass | 3,628.599 kg | 3,618.505 kg |
| Incident gas captured | 99.98049% | 99.98065% |
| Change in reserve gas inventory | +0.00036 kg | **+10.008 kg** |
| Cryogenic/coast-processing electrical ledger | 36.917 GJ | 36.818 GJ |
| One-pass dry-mass/new-liquid diagnostic | 355.878 days | **358.790 days** |
| Accepted periodic fixed-store payoff | — | **Not established** |

Almost all the approximately 10 kg liquid difference is explained by gas left
in the thrust reserve, rather than a collection failure. Its energy also changes
by about −1.34 MJ. That reserve state must be carried or deliberately restored;
it cannot be reset for free before claiming a repeatable payoff.

The hottest downstream local coolant reaches about **496.35 K**, within the
declared 500 K sizing limit but with only a **3.65 K** margin. The conservative
low-pressure boiling screen retains about 28.9 K margin. Local coolant ends
roughly 10.33 / 2.67 / 2.60 / 1.15 K warmer than its arbitrary initial 290 K.
The first downstream metal rack ends warmer, while the others end colder.
These are physical state mismatches, not integration failures.

Receiver cooling during coast is now visible in the pressure history. Rack 5
absorbs approximately **525 MJ net** from gas, compared with 453 MJ in the
deployed-sheet comparator, and continues to cool through its loop without
opening an extraction hatch. The gas purge schedule is retained for this
comparison; eliminating that purge or specifying a different residual-control
policy is a separate change.

![Coupled first-pass gas and coolant response](coupled_first_pass.png)

## Numerical evidence and limits

The default case reproduces its previous development result at **355.878313
days**. The four-cell coupled run finishes in about 210 s; eight cells finish in
241 s; a tighter four-cell integration finishes in 269 s. All use the existing
300 s / 250,000-RHS limits. None exhausts either limit.

Doubling the solid grid changes new liquid by **0.00020 kg** and peak solid
temperature by about 0.063 K. The final local coolant temperature changes by up
to 0.202 K, so the four-cell grid is not sufficient to assert 0.1 K thermal
closure. Tightening the four-cell ODE tolerance changes liquid by **0.00065 kg**.
Species residuals stay below 6e−11 kg and total-energy residuals below 2.3e−8 MJ.
Instantaneous thermal-port balances are checked inside the cycle.

A separate [event-boundary replay](coupled_event_results.json) explicitly adds
coolant startup, deployment completion and pump/stow cutoff to the integrator's
segments. It completes in 216 s, changing first-pass liquid by only 1.8e−8 kg.
The active component also rejects spatial solid enthalpies outside its property
domain instead of silently clipping them. Its
[separate exact-source manifest](coupled_event_evidence.json) preserves this
implementation without rewriting the first comparison's archive.

These checks establish the implemented coupling and conservation. They do not
validate the inherited effective thermal-gap approximation, gas distribution,
compressor map, coolant-film scenario, material life or the mechanical packages.
The [carried-state sequence](CARRIED.md) now completes two passes before stopping:
the second exceeds its declared local-fluid sizing temperature and misses the
fixed receiver fill target. It preserves all base and coolant states without
an internal candidate-to-closure loop or temperature reset. Only a periodic,
constrained comparison can justify a payoff claim.

## Reproduction and frozen evidence

```sh
.venv/bin/python -m investigations.fixed_stores.coupled_run --output results/transient/fixed_stores/coupled/baseline
.venv/bin/python -m investigations.fixed_stores.coupled_run --cooling routed --nodes 4 --output results/transient/fixed_stores/coupled/routed_n4
.venv/bin/python -m investigations.fixed_stores.coupled_run --cooling routed --nodes 8 --output results/transient/fixed_stores/coupled/routed_n8
.venv/bin/python -m investigations.fixed_stores.coupled_run --cooling routed --nodes 4 --rtol 2e-9 --output results/transient/fixed_stores/coupled/routed_n4_tight
.venv/bin/python -m pytest -q tests/test_thermal_ports.py
```

Completed paths refuse overwrite. [The result register](coupled_results.json)
contains all margins, reserve changes, hardware breakdowns and comparisons.
[The immutable manifest](coupled_evidence.json) hashes named inputs, summaries,
compact curves and an archive of the exact primary/component source. Full
cycle trajectories remain ignored. This is development evidence, not a revision
of the published design assets.
