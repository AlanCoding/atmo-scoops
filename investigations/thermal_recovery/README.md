# Coast recovery and warm-fluid phase audit

The saved pressure-family cycle has substantial **radiative cooldown time** in
its present geometry. Its separate warm heat-rejection system is less fully
specified: the simulated buffer reaches **429.59 K**, which cannot be the hot
end of an ordinary liquid-ammonia loop. This investigation checks both statements
without changing the published reference or claiming a new closed design.

## Five heat stores, with different release schedules

Gas transfers heat to each finite rack while its chamber is in service. Racks
1–4 are purged and released at 720 s; rack 5 remains inside the receiver until
4,320 s, after coast processing and evacuation. The last rack can continue
cooling retained gas, but receives no simultaneous direct-space radiation credit.
Its temperature at deployment is therefore below its earlier maximum.

| Rack | Material | Peak / release temperature, K | Available equivalent full exposure, s | Required exposure to initial + 0.1 K, s |
|---|---|---:|---:|---:|
| 1 | SiC | 866.11 / 866.11 | 4,402.8 | 793.0 |
| 2 | Al | 490.21 / 490.21 | 4,421.7 | 426.6 |
| 3 | Al | 447.27 / 447.27 | 4,424.8 | 411.2 |
| 4 | Al | 405.56 / 405.55 | 4,426.0 | 465.6 |
| 5 | Al | 346.55 / 326.53 | 824.2 | 159.4 |

These values are independently integrated from the saved release temperatures,
temperature-dependent heat capacity, two emitting faces, emissivity 0.8, view
factor 0.7 and absorbed environmental flux 80 W/m². Deployment/retraction ramps
reduce elapsed time to `integral(exposure_fraction dt)`. This is an audit of the
model's thermal opportunity, **not proof that all that area sees space**.

For a lumped plate, the independent quadrature is

```
exposure_required = M/(A F) integral[ cp(T)/(epsilon sigma T^4 − q_abs) dT ]
```

It also includes the existing controller's 0.5 K taper near the starting
temperature. Exact arrival at that floor is asymptotic; reporting a finite time
to exactly the floor would be misleading. With zero environmental load and
constant cp, the calculation recovers the analytical `T^-3` cooling law.

Halving emissivity alone still permits all five racks to recover under this
saved schedule; required exposures become 1,794, 999, 974, 1,122 and 412 s.
Halving view factor doubles the base times. Conversely, emissivity 0.4 combined
with 240 W/m² absorbed flux has an equilibrium above the approximately 300 K
reset temperatures. **No amount of waiting restores those states.** Orientation,
coatings, shielding and the real environmental balance are therefore essential.
The flux cases are sensitivities, not a probabilistic orbital-environment model.

The current radiation taper implies active control of view or thermal coupling.
Without it, the sheets would continue cooling below their prescribed starting
temperatures. Such control needs a physical mechanism and its own mass and
reliability treatment; it is not an electrical heater implicitly counted here.

## Material identity and spatial accessibility

At peak temperature, the current conductivity assumptions give half-thickness
diffusion times of about **0.048 s for SiC and 0.004–0.008 s for Al**. That supports
a thin-sheet through-thickness screen under distributed heating. It says nothing
about metre-scale conduction from a leading edge or from a widely spaced coolant
tube. Those times scale with distance squared. The separate
[edge-conduction model](../front_rack_tip/AXIAL_MODEL.md) addresses localized
loading; a favorable bulk Biot number cannot qualify the edge.

[NIST's sintered alpha-SiC evaluation](https://srdata.nist.gov/CeramicDataPortal/Scd/Z00501)
reports conductivity declining from 114 W/(m K) at 20 °C to 55.1 at 500 °C and
35.7 at 1,000 °C. The present constant 40 is a conservative bulk-conduction
screen for that grade over much of this range, not a universal SiC property.
[NASA's C/SiC composite data](https://tpsx.arc.nasa.gov/MaterialProperty?id=26&property=4)
instead give much lower through-thickness conductivity. Monolithic ceramic and
carbon-fibre composite are not interchangeable procurement specifications.
[INL's monolithic-SiC models](https://mooseframework.inl.gov/bison/source/materials/MonolithicSiCThermal.html)
also distinguish material processing and conductivity models and document heat-
capacity uncertainty. No grade, join, support stress, thermal-shock limit or
thousands-cycle fatigue qualification follows from a melting-point comparison.

Aluminum's emissivity 0.8 is a **surface-treatment assumption**, not a bare-metal
property. [NASA thermal-control guidance](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/)
distinguishes solar absorption from infrared emissivity and notes optical-property
changes in service. A suitable treatment must also survive oxygen exposure,
folding, supports and the hot-pass temperature. The tests here verify heat
accounting, not that coating life.

## Warm buffer and transport loop are separate components

The model contains 556.4 t of generic material with cp = 2,000 J/(kg K), starting
at 340 K. Its maximum sensible-energy rise is **99.70 GJ**. Its material and
containment are not specified by the phrase “warm buffer.” Electricity losses,
motor losses, coast compression and refrigeration heat enter this inventory;
the directly radiating racks have their own heat ledgers.

[NIST ammonia phase data](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7664417&Mask=214)
place the critical temperature near 405.4 K. The HEOS equation used in this
calculation gives 405.56 K; either excludes liquid ammonia at 429.59 K. At 340 K,
ammonia already needs pressure above about **3.08 MPa** to remain liquid. Pressure
alone cannot restore a liquid-vapour distinction above the critical temperature.
A supercritical loop would be a different engineered system, with different
properties and pressure hardware.

An illustrative **water** transport loop at 1 MPa stays liquid over the saved
warm range; saturation pressure at 429.59 K is about 0.564 MPa. Carrying 100 MW
from 340 to 400 K requires approximately **396 kg/s**. For an explicitly assumed
200 kPa circuit pressure drop and 70% pump efficiency, pump input is **118 kW**.
That does not select the pipe network: headers, pressure skins, freeze protection,
heat-exchanger approaches, expansion volume and deployment connections still
need sizing. The 200 kPa is a sensitivity input, not a measured circuit loss.
No water heat-capacity mass credit is applied to the primary buffer.

An alternative is a colder ammonia radiator coupled to a separate hotter store.
It loses high-temperature radiation capacity and requires finite exchanger
conductance; a heat pump cannot be omitted if the chosen heat-flow direction
requires one. The present radiative maximum is roughly **89 MW**, but actual
deployed duty depends on schedule and temperature. This is not the instantaneous
heat-load capacity of a selected panel network.

## Reproduction and disposition

```sh
PYTHONPATH=. .venv/bin/python investigations/thermal_recovery/run.py
.venv/bin/python -m pytest -q tests/test_thermal_recovery.py
```

[Generated numerical register](../../results/transient/thermal_recovery/screen.json)
retains source, temperatures, phase limits, exposed areas and sensitivity margins.
Tests compare quadrature to an independent closed-form limit, check area scaling,
reject unattainable equilibrium temperatures and conserve pump enthalpy duty.
Issue #14 remains open for a selected material/loop/pressure-panel design and
its coupled replay. The present evidence supports a cooldown opportunity and
identifies a fluid-identity error; it does not qualify the mechanism or lifetime.

The subsequent [water inventory model](WATER_STORE.md) replaces the generic store
optionally with finite fluid expansion, pressure containment and conserved
internal energy. Its cycle comparisons are separate from this earlier audit.

The [radiator transport calculation](RADIATOR.md) then resolves the cooler fin
and coolant temperatures, pipe/header pumping and installed material/fluid
volumes. It replaces neither the heat-store history nor the primary payoff with
a static heat-rejection percentage.
